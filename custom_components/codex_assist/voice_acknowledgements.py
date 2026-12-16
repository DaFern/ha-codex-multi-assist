"""Finite progress speech, never action authority or a success receipt."""

import asyncio
import re
import secrets
from dataclasses import dataclass

ACK_TIMEOUT = 10
CONTEXT_TIMEOUT = 2
STOP_TIMEOUT = 2
_TOKEN = re.compile(r"[0-9a-f]{32}")
_QUERY = re.compile(
    r"^(?:what|when|where|who|whose|which|why|how|is|are|was|were|"
    r"do|does|did|have|has|check|find|search|look up|tell me)\b",
)


def acknowledgement(text):
    """Use only current wording to select a public constant, not a model."""
    clean = re.sub(r"\s+", " ", str(text).strip().lower())
    clean = re.sub(r"^(?:(?:please|hey jarvis|jarvis)[, ]+)+", "", clean)
    clean = re.sub(r"^(?:can|could|would|will) you (?:please )?", "", clean)
    return "Just checking that." if _QUERY.match(clean) else "One moment."


def _commands(runtime):
    """Discover exact response-capable definitions, never guess service IDs."""
    from aioesphomeapi import SupportsResponseType, UserServiceArgType

    wanted = {
        "vs_progress_context": (),
        "vs_progress_play": ("turn_id", "playback_id", "url", "phrase"),
        "vs_progress_stop": ("turn_id", "playback_id"),
    }
    found = {}
    for service in runtime.services.values():
        if service.name not in wanted:
            continue
        if (
            service.name in found or type(service.key) is not int
            or tuple(arg.name for arg in service.args) != wanted[service.name]
            or any(arg.type != UserServiceArgType.STRING for arg in service.args)
            or service.supports_response not in {
                SupportsResponseType.OPTIONAL, SupportsResponseType.ONLY,
            }
        ):
            return None
        found[service.name] = service
    if set(found) != set(wanted) or len({s.key for s in found.values()}) != len(wanted):
        return None
    return found


@dataclass(frozen=True)
class _Transport:
    """Pinned native encrypted connection; audio-only, not an action grant."""

    satellite: object
    runtime: object
    connection: object
    commands: dict
    context: object

    @classmethod
    def capture(cls, satellite, context):
        try:
            runtime = satellite.config_entry.runtime_data
            commands = _commands(runtime)
            if commands is None:
                return None
            result = cls(satellite, runtime, satellite.cli._connection, commands, context)
            return result if result.alive() else None
        except (AttributeError, ImportError, TypeError, ValueError):
            return None

    def alive(self):
        try:
            client = self.runtime.client
            commands = _commands(self.runtime)
            return bool(
                self.satellite.config_entry.runtime_data is self.runtime
                and self.runtime.available and client is self.satellite.cli
                and client.is_connected and client.noise_psk
                and client._connection is self.connection
                and commands is not None
                and all(commands[name] is service for name, service in self.commands.items())
            )
        except (AttributeError, ImportError, TypeError, ValueError):
            return False

    async def call(self, name, data, timeout):
        from homeassistant.components.esphome.manager import execute_service
        from homeassistant.core import ServiceCall

        if not self.alive() or name not in self.commands:
            raise ValueError("Progress connection changed")
        service = self.commands[name]
        async with asyncio.timeout(timeout):
            result = await execute_service(
                self.runtime, service, ServiceCall(
                    hass=self.satellite.hass, domain="esphome", service=name,
                    data=data, context=self.context, return_response=True,
                ),
                supports_response=service.supports_response,
            )
        if not self.alive():
            raise ValueError("Progress connection changed")
        return result


@dataclass(frozen=True)
class Playback:
    """One in-flight progress utterance; completion is not turn completion."""

    turn_id: str
    playback_id: str


async def _play(satellite, phrase, *, active, current, context, failed):
    """Audio-only child: no tools, policy scope, identity or model work."""
    if not current():
        raise ValueError("Progress speech no longer owns this turn")
    transport = _Transport.capture(satellite, context)
    if transport is None:
        return False
    # Capability/context failure before sending any audio is optional feedback
    # failure. Unsupported clients must NEVER receive a native announcement.
    try:
        ready = await transport.call("vs_progress_context", {}, CONTEXT_TIMEOUT)
    except asyncio.CancelledError:
        raise
    except Exception:
        if not current():
            raise ValueError("Progress turn changed") from None
        return False
    if not current():
        raise ValueError("Progress turn changed")
    if (
        type(ready) is not dict or set(ready) != {"version", "turn_id", "ready"}
        or type(ready["version"]) is not int or ready["version"] != 1
        or type(ready["ready"]) is not bool or not ready["ready"]
        or type(ready["turn_id"]) is not str or not _TOKEN.fullmatch(ready["turn_id"])
    ):
        return False
    record = Playback(ready["turn_id"], secrets.token_hex(16))
    ids = {"turn_id": record.turn_id, "playback_id": record.playback_id}
    submitted = finished = False
    try:
        async with asyncio.timeout(ACK_TIMEOUT):
            media = await satellite._resolve_announcement_media_id(
                phrase, None, preannounce_media_id=None,
            )
            if not current() or not transport.alive():
                raise ValueError("Progress speech transport changed")
            active[satellite.entity_id] = record
            # Once submitted, silence is uncertain until the exact receipt or
            # exact-ID cleanup. Generic native TTS callbacks are NOT receipts.
            submitted = True
            receipt = await transport.call("vs_progress_play", {
                **ids, "url": media.media_id,
                "phrase": "query" if phrase == "Just checking that." else "action",
            }, ACK_TIMEOUT)
            if (
                type(receipt) is not dict
                or set(receipt) != {"version", "turn_id", "playback_id", "status"}
                or type(receipt["version"]) is not int or receipt["version"] != 1
                or any(receipt[key] != value for key, value in ids.items())
                or receipt["status"] != "finished"
            ):
                raise ValueError("Progress playback not confirmed")
            if not current():
                raise ValueError("Progress speech transport changed")
            finished = True
            return True
    except asyncio.CancelledError:
        raise
    except Exception:
        if submitted or not current():
            failed()
            raise
        # Synthesis failed before any playback request: continue normally.
        return False
    finally:
        if submitted and not finished and transport.alive():
            # Cleanup may run after policy revocation: it can only stop this
            # sound, never transfer authority or target a replacement connection.
            # The device also bounds playback and ends a failed turn locally.
            try:
                await transport.call("vs_progress_stop", ids, STOP_TIMEOUT)
            except (Exception, asyncio.CancelledError):
                pass
        if active.get(satellite.entity_id) is record:
            active.pop(satellite.entity_id)


def audio_barrier_required(tool, args):
    """Conservative scheduling only; never infer permission from the model."""
    from .guest_control import GuestOnOffTool
    from .protected_devices import ProtectedDeviceTool

    if type(tool) is ProtectedDeviceTool and args.get("action") == "state":
        return False
    if type(tool) is GuestOnOffTool:
        quiet = args.get("operation") in {"turn_on", "turn_off"}
        domains = {"light", "fan"}
    elif type(tool) is ProtectedDeviceTool:
        quiet = args.get("action") in {
            "turn_on", "turn_off", "set_light", "set_fan_speed", "set_temperature",
            "set_hvac_mode", "set_preset", "open_blind", "close_blind",
            "stop_blind", "set_blind_position",
        }
        domains = {"light", "fan", "climate", "cover"}
    else:
        return True
    ids = args.get("entity_ids")
    catalogue = {
        row["entity_id"]: row for row in getattr(tool, "reference_catalogue", ())
    }
    # Aliases, groups, switches, media/music, timer effects and unknown tools
    # wait. No indirect reference can disguise a potentially audible target.
    return not (
        quiet and type(ids) is list and 0 < len(ids) <= 32
        and all(
            type(eid) is str and eid.partition(".")[0] in domains
            and eid in catalogue and "members" not in catalogue[eid]
            for eid in ids
        )
    )


class SpokenProgress:
    """Owned, joined audio task; the model and all permissions stay on the owner."""

    def __init__(self, *, current, validate):
        self.owner = asyncio.current_task()
        self.current = current
        self.validate = validate
        self.task = None
        self.closing = False
        self.failed = False

    async def check(self):
        if (
            asyncio.current_task() is not self.owner
            or self.failed or not self.current()
            or not await self.validate() or not self.current()
        ):
            raise asyncio.CancelledError("Voice progress scope changed")
        if self.task is not None and self.task.done() and (
            self.task.cancelled() or self.task.exception() is not None
        ):
            raise asyncio.CancelledError("Voice progress playback was not confirmed")

    async def start(self, satellite, text, *, active, context):
        if _Transport.capture(satellite, context) is None:
            # No extra progress scheduling/checks on legacy/unsupported clients.
            # Their ordinary model and per-effect permission guards stay in charge.
            return
        await self.check()
        self.task = asyncio.create_task(
            _play(
                satellite, acknowledgement(text), active=active,
                current=self.current, context=context, failed=self._fail,
            ),
            name="codex-voice-progress",
        )
        self.task.add_done_callback(self._finished)

    def _fail(self):
        self.failed = True
        # Do not wait for bounded exact-audio cleanup before cancelling model/
        # IO work. The owner joins that cleanup without transferring authority.
        if not self.closing and not self.owner.done():
            self.owner.cancel("Voice progress playback failed")

    def _finished(self, task):
        # Interrupt outstanding model/IO work immediately on audio failure.
        # Already admitted effects cannot be rolled back and are never replayed.
        failed = task.cancelled() or task.exception() is not None
        if failed and not self.closing and not self.owner.done():
            self._fail()

    async def wait(self):
        if self.task is None:
            return
        try:
            played = await asyncio.shield(self.task)
        except (Exception, asyncio.CancelledError):
            raise asyncio.CancelledError("Voice progress playback was not confirmed") from None
        if not played:
            return
        await self.check()

    async def before_tool(self, tool, args):
        if self.task is None:
            return
        await self.check()
        if audio_barrier_required(tool, args):
            await self.wait()

    async def before_model(self):
        if self.task is not None:
            await self.check()

    async def close(self):
        self.closing = True
        if self.task is not None:
            if not self.task.done() and not self.failed:
                self.task.cancel()
            await asyncio.gather(self.task, return_exceptions=True)
