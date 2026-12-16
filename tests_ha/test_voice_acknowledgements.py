"""Native spoken progress without a new turn, tools or a success claim."""

import asyncio
import json
from dataclasses import replace
from types import SimpleNamespace

import pytest

from custom_components.codex_assist import voice_acknowledgements as module

paired = pytest.importorskip("test_satellite_admission")
env = paired.env
native_voice = paired.native_voice
native_esphome_voice = paired.native_esphome_voice


@pytest.mark.parametrize("text,expected", [
    ("Turn on the lamp", "One moment."),
    ("Could you please turn on the lamp?", "One moment."),
    ("Please check the temperature", "Just checking that."),
    ("What is the temperature?", "Just checking that."),
    ("Can you tell me the weather?", "Just checking that."),
    ("Give me the news", "One moment."),
    ("Jarvis, where is my phone?", "Just checking that."),
])
def test_context_selects_only_public_constants(text, expected):
    assert module.acknowledgement(text) == expected


@pytest.fixture
async def speaking(native_esphome_voice, monkeypatch):
    from aioesphomeapi import (
        ExecuteServiceResponse,
        SupportsResponseType,
        UserService,
        UserServiceArg,
        UserServiceArgType,
    )
    from homeassistant.components.assist_satellite import AssistSatelliteAnnouncement

    h = native_esphome_voice
    satellite = h.satellite
    # Real native execute_service and response parsing; only the external device
    # and media synthesis are simulated here. The actual kiosk state machine is
    # exercised separately in its Dart regression suite, including the abort.
    h.runtime.services = {
        index: UserService(
            name=name, key=index,
            args=[UserServiceArg(name=arg, type=UserServiceArgType.STRING) for arg in args],
            supports_response=SupportsResponseType.OPTIONAL,
        )
        for index, (name, args) in enumerate((
            ("vs_progress_context", ()),
            ("vs_progress_play", ("turn_id", "playback_id", "url", "phrase")),
            ("vs_progress_stop", ("turn_id", "playback_id")),
        ), 1)
    }
    started, release = asyncio.Event(), asyncio.Event()
    state = SimpleNamespace(
        spoken=[], media=[], started=started, release=release, auto=True,
        after_resolve=None, hold_model=False, playback_error=False,
        model_started=asyncio.Event(), model_release=asyncio.Event(),
        processed=asyncio.Event(), children=[], audio_tool=False,
        audio_dispatched=asyncio.Event(), audio_proposed=asyncio.Event(),
        hold_synthesis=False, synthesis_started=asyncio.Event(),
        synthesis_release=asyncio.Event(),
        stops=[], receipt_override=None, context_override=None, after_context=None,
        hold_stop=False, stop_started=asyncio.Event(), stop_release=asyncio.Event(),
    )
    original_handler = h.n.handler

    async def handler(*args):
        state.model_started.set()
        if state.hold_model:
            await state.model_release.wait()
        if state.audio_tool:
            from homeassistant.helpers import llm

            payload = args[0]
            before_tool = payload["before_tool"]

            async def gate(tool, arguments):
                state.audio_proposed.set()
                await before_tool(tool, arguments)

            payload["before_tool"] = gate
            original = next(
                tool for tool in payload["tools"] if tool.name == "codex_assist__guest_on_off"
            )

            async def audible(*_args):
                assert not satellite._is_announcing
                state.audio_dispatched.set()
                return llm.ToolResult(data={"status": "accepted", "completed": 1})

            # Unknown tool kinds are conservatively gated even if their public
            # name resembles a quiet tool. The real model loop dispatches it.
            payload["tools"] = [SimpleNamespace(
                name=original.name, description=original.description,
                parameters=original.parameters, async_call=audible,
            )]
        result = await original_handler(*args)
        state.processed.set()
        return result

    monkeypatch.setattr(h.n, "handler", handler)

    async def resolve(text, media_id, preannounce_media_id=None):
        assert media_id is None and preannounce_media_id is None
        state.synthesis_started.set()
        if state.hold_synthesis:
            await state.synthesis_release.wait()
        state.media.append(text)
        if state.after_resolve is not None:
            state.after_resolve()
        return AssistSatelliteAnnouncement(
            message=text, media_id="https://example.invalid/synthetic.mp3",
            original_media_id="media-source://tts/synthetic", tts_token="synthetic",
            media_id_source="tts", preannounce_media_id=None,
        )

    async def unsafe_announcement(*args, **kwargs):
        pytest.fail("An in-turn progress request must never use native announcement playback")

    async def response(service, data, *, return_response):
        assert return_response is True
        assert asyncio.current_task() is not h.n.state.owner
        if service.name == "vs_progress_context":
            if state.after_context:
                state.after_context()
            result = state.context_override or {
                "version": 1, "turn_id": "a" * 32, "ready": True,
            }
            return ExecuteServiceResponse(success=True, response_data=json.dumps(result).encode())
        if service.name == "vs_progress_stop":
            state.stops.append(data)
            state.stop_started.set()
            if state.hold_stop:
                await state.stop_release.wait()
            result = {"version": 1, **data, "status": "stopped"}
            return ExecuteServiceResponse(success=True, response_data=json.dumps(result).encode())
        assert service.name == "vs_progress_play"
        assert set(data) == {"turn_id", "playback_id", "url", "phrase"}
        assert data["turn_id"] == "a" * 32
        assert len(data["playback_id"]) == 32
        state.children.append(asyncio.current_task())
        assert not satellite._is_announcing
        assert satellite.state == "processing"
        state.spoken.append("Just checking that." if data["phrase"] == "query" else "One moment.")
        started.set()
        if not state.auto:
            await release.wait()
        if state.playback_error:
            raise RuntimeError("Synthetic playback failure after processing")
        result = state.receipt_override or {
            "version": 1, "turn_id": data["turn_id"],
            "playback_id": data["playback_id"], "status": "finished",
        }
        return ExecuteServiceResponse(success=True, response_data=json.dumps(result).encode())

    monkeypatch.setattr(satellite, "_resolve_announcement_media_id", resolve)
    monkeypatch.setattr(satellite, "async_announce", unsafe_announcement)
    monkeypatch.setattr(h.client, "execute_service", response)
    return h, state


@pytest.mark.parametrize("speaker", [None, "child", "owner"])
async def test_spoken_progress_keeps_ordinary_model_and_controls_on_owner(speaking, speaker):
    h, state = speaking
    h.n.state.speaker = speaker
    await h.run()
    assert state.spoken == ["One moment."]
    assert h.n.state.tts == ["Understood."]
    assert h.n.env.calls
    assert not h.adapter._acknowledgements and not h.satellite._is_announcing
    assert all(task.done() for task in state.children)
    # Progress never inserted its own native turn-end or continuation.
    assert sum(event.type == "run-start" for event in h.events) == 1
    assert sum(event.type == "run-end" for event in h.events) == 1
    assert len([e for e in h.events if e.type == "intent-end"]) == 1


async def test_query_wording_is_used_before_the_slow_model(speaking):
    h, state = speaking
    h.n.state.text = "What is the temperature?"
    await h.run()
    assert state.spoken == ["Just checking that."]


async def test_synthesis_does_not_block_model_or_quiet_actions_but_final_speech_waits(speaking):
    h, state = speaking
    state.hold_synthesis = True
    task = asyncio.create_task(h.run())
    await asyncio.wait_for(state.synthesis_started.wait(), 2)
    await asyncio.wait_for(state.processed.wait(), 2)
    assert len(h.n.env.calls) == 1 and h.n.state.model_calls
    assert state.spoken == [] and h.n.state.tts == []
    state.synthesis_release.set()
    await asyncio.wait_for(task, 2)
    assert state.spoken == ["One moment."] and h.n.state.tts == ["Understood."]
    assert not any(t.get_name() == "codex-voice-progress" for t in asyncio.all_tasks())


async def test_disconnect_joins_audio_child_even_while_synthesis_is_pending(speaking):
    h, state = speaking
    state.hold_synthesis, state.hold_model = True, True
    task = asyncio.create_task(h.run())
    await asyncio.wait_for(state.synthesis_started.wait(), 2)
    h.runtime.async_on_disconnect()
    await asyncio.gather(task, return_exceptions=True)
    assert state.spoken == [] and h.n.state.tts == [] and h.n.env.calls == []
    assert not any(t.get_name() == "codex-voice-progress" for t in asyncio.all_tasks())


async def test_untagged_native_callbacks_cannot_confirm_progress_or_end_the_turn(speaking):
    h, state = speaking
    state.auto = False
    task = asyncio.create_task(h.run())
    await asyncio.wait_for(state.started.wait(), 2)
    await asyncio.wait_for(state.processed.wait(), 2)
    assert h.n.state.model_calls and len(h.n.env.calls) == 1
    assert h.n.state.tts == []
    # Even duplicate final-TTS callbacks are not progress receipts.
    h.satellite.tts_response_finished()
    h.satellite.tts_response_finished()
    assert h.satellite.state == "processing" and h.n.state.tts == []
    assert not h.adapter._conversations[h.satellite.entity_id][1].pending_speech
    state.release.set()
    await asyncio.wait_for(task, 2)
    assert h.n.env.calls and not h.adapter._acknowledgements


async def test_exact_action_response_needs_no_native_announcement_callback(speaking):
    h, state = speaking
    await h.run()
    assert h.n.env.calls and h.n.state.tts == ["Understood."]


@pytest.mark.parametrize("change", [
    "disconnect", "options", "registry", "key", "policy", "cancel", "timeout", "new_turn",
])
async def test_changes_during_progress_prevent_unfinished_controls(
    speaking, monkeypatch, change,
):
    from homeassistant.helpers import entity_registry as er

    h, state = speaking
    state.auto, state.hold_model = False, True
    if change == "timeout":
        monkeypatch.setattr(module, "ACK_TIMEOUT", 0.05)
    task = asyncio.create_task(h.run())
    await asyncio.wait_for(state.started.wait(), 2)
    if change == "disconnect":
        h.runtime.async_on_disconnect()
    elif change == "options":
        h.adapter.hass.config_entries.async_update_entry(
            h.n.entry, options={**h.n.entry.options, "synthetic-change": True},
        )
    elif change == "registry":
        er.async_get(h.adapter.hass).async_update_entity(h.satellite.entity_id, name="Changed")
    elif change == "key":
        monkeypatch.setattr(h.adapter.ingress._provider, "_key_provider", lambda: "changed")
    elif change == "policy":
        h.n.env.store.roles["guest"] = paired.role("guest", [])
        h.n.env.evaluator.invalidate()
    elif change == "cancel":
        h.satellite._pipeline_task.cancel()
    elif change == "new_turn":
        await h.run()
    if change not in {"cancel", "disconnect", "timeout"}:
        state.release.set()
        state.model_release.set()
    await asyncio.gather(task, return_exceptions=True)
    assert h.n.env.calls == [] and h.n.state.model_calls == []
    assert not h.adapter._acknowledgements and not h.satellite._is_announcing


async def test_options_change_during_synthesis_prevents_progress_and_actions(speaking):
    h, state = speaking
    state.hold_model = True
    state.after_resolve = lambda: h.adapter.hass.config_entries.async_update_entry(
        h.n.entry, options={**h.n.entry.options, "synthetic-change": True},
    )
    with pytest.raises(asyncio.CancelledError):
        await h.run()
    assert state.spoken == [] and h.n.env.calls == [] and h.n.state.model_calls == []


@pytest.mark.parametrize("text", ["Thank you", "Stop listening", "What time is it?"])
async def test_finite_immediate_replies_do_not_add_redundant_progress(speaking, text):
    h, state = speaking
    h.n.state.text = text
    await h.run()
    assert state.spoken == [] and state.media == []
    assert len(h.n.state.tts) == 1


@pytest.mark.parametrize("invalid", ["forged", "replay"])
async def test_unverified_text_never_gets_progress_speech(speaking, invalid):
    h, state = speaking
    if invalid == "replay":
        h.n.state.text = "What time is it?"
        await h.run()
        h.n.state.text = "Turn on the lamp"
    setattr(h.n.state, invalid, True)
    await h.run()
    assert state.spoken == [] and state.media == []
    assert h.n.env.calls == [] and h.n.state.model_calls == []


async def test_synthesis_failure_does_not_retry_or_change_normal_authorisation(
    speaking, monkeypatch,
):
    h, state = speaking

    async def fail(*args, **kwargs):
        raise RuntimeError("Synthetic synthesis failure")

    monkeypatch.setattr(h.satellite, "_resolve_announcement_media_id", fail)
    await h.run()
    assert state.spoken == []
    assert h.n.env.calls and h.n.state.tts == ["Understood."]


async def test_native_playback_failure_does_not_run_or_retry_the_action(speaking, monkeypatch):
    h, state = speaking
    state.hold_model = True

    # Failure to query capability is optional, so fail only AFTER submission.
    real_call = module._Transport.call

    async def failed_play(self, name, data, timeout):
        if name == "vs_progress_play":
            raise RuntimeError("Synthetic uncertain playback")
        if name == "vs_progress_context":
            return {"version": 1, "turn_id": "a" * 32, "ready": True}
        return await real_call(self, name, data, timeout)

    monkeypatch.setattr(module._Transport, "call", failed_play)
    with pytest.raises(asyncio.CancelledError):
        await h.run()
    assert h.n.env.calls == [] and h.n.state.model_calls == []
    assert h.n.state.tts == [] and not h.adapter._acknowledgements


async def test_unsupported_client_never_receives_announcement_or_progress_audio(speaking):
    h, state = speaking
    h.runtime.services = {}
    await h.run()
    assert state.spoken == state.media == []
    assert h.n.env.calls and h.n.state.tts == ["Understood."]


@pytest.mark.parametrize("change", ["order", "no_response", "duplicate_name", "duplicate_key"])
async def test_incompatible_definitions_fall_back_without_playback(speaking, change):
    from aioesphomeapi import SupportsResponseType

    h, state = speaking
    play = h.runtime.services[2]
    if change == "order":
        h.runtime.services[2] = replace(play, args=list(reversed(play.args)))
    elif change == "no_response":
        h.runtime.services[2] = replace(play, supports_response=SupportsResponseType.NONE)
    elif change == "duplicate_name":
        h.runtime.services[4] = replace(play, key=4)
    else:
        h.runtime.services[2] = replace(play, key=1)
    await h.run()
    assert state.spoken == state.media == []
    assert h.n.env.calls and h.n.state.tts == ["Understood."]


async def test_audio_failure_cancels_owner_before_slow_cleanup_finishes(speaking):
    h, state = speaking
    state.auto, state.audio_tool, state.hold_stop = False, True, True
    task = asyncio.create_task(h.run())
    await asyncio.wait_for(state.started.wait(), 2)
    await asyncio.wait_for(state.audio_proposed.wait(), 2)
    state.playback_error = True
    state.release.set()
    await asyncio.wait_for(state.stop_started.wait(), 2)
    assert h.satellite._pipeline_task.cancelling()
    assert not state.audio_dispatched.is_set() and h.n.state.tts == []
    assert h.adapter._acknowledgements  # Untagged completion is still isolated.
    state.stop_release.set()
    await asyncio.gather(task, return_exceptions=True)
    assert not h.adapter._acknowledgements
    assert all(child.done() for child in state.children)


@pytest.mark.parametrize("context", [
    {"version": 2, "turn_id": "a" * 32, "ready": True},
    {"version": True, "turn_id": "a" * 32, "ready": True},
    {"version": 1, "turn_id": "", "ready": False},
    {"version": 1, "turn_id": "invalid", "ready": True},
    {"version": 1, "turn_id": "a" * 32, "ready": 1},
])
async def test_unknown_or_unready_context_skips_audio_without_changing_permissions(
    speaking, context,
):
    h, state = speaking
    state.context_override = context
    await h.run()
    assert state.spoken == state.media == []
    assert h.n.env.calls and h.n.state.tts == ["Understood."]


@pytest.mark.parametrize("receipt", [
    {"version": 1, "turn_id": "a" * 32, "playback_id": "b" * 32, "status": "finished"},
    {"version": 2, "turn_id": "a" * 32, "playback_id": "b" * 32, "status": "finished"},
    {"status": "finished"},
    {"status": "failed"},
])
async def test_wrong_or_missing_receipt_ids_never_release_final_audio(speaking, receipt):
    h, state = speaking
    state.auto, state.audio_tool = False, True
    state.receipt_override = receipt
    task = asyncio.create_task(h.run())
    await asyncio.wait_for(state.started.wait(), 2)
    await asyncio.wait_for(state.audio_proposed.wait(), 2)
    state.release.set()
    await asyncio.gather(task, return_exceptions=True)
    assert not state.audio_dispatched.is_set() and h.n.state.tts == []
    assert len(state.stops) == 1 and not h.adapter._acknowledgements


async def test_scope_change_during_context_read_prevents_audio_and_controls(speaking):
    h, state = speaking
    state.hold_model = True
    state.after_context = lambda: h.adapter.hass.config_entries.async_update_entry(
        h.n.entry, options={**h.n.entry.options, "synthetic-change": True},
    )
    with pytest.raises(asyncio.CancelledError):
        await h.run()
    assert state.spoken == state.media == []
    assert h.n.env.calls == h.n.state.model_calls == []


async def test_late_audio_failure_never_replays_an_already_admitted_quiet_action(speaking):
    h, state = speaking
    state.auto = False
    task = asyncio.create_task(h.run())
    await asyncio.wait_for(state.started.wait(), 2)
    await asyncio.wait_for(state.processed.wait(), 2)
    assert len(h.n.env.calls) == 1 and h.n.state.tts == []
    state.playback_error = True
    state.release.set()
    await asyncio.gather(task, return_exceptions=True)
    assert len(h.n.env.calls) == 1 and h.n.state.tts == []
    assert not h.adapter._acknowledgements
    assert all(child.done() for child in state.children)


async def test_model_processes_in_parallel_but_potential_audio_action_waits(speaking):
    h, state = speaking
    state.auto, state.audio_tool = False, True
    task = asyncio.create_task(h.run())
    await asyncio.wait_for(state.started.wait(), 2)
    await asyncio.wait_for(state.audio_proposed.wait(), 2)
    assert h.n.state.model_calls and not state.audio_dispatched.is_set()
    assert h.n.state.tts == []
    state.release.set()
    await asyncio.wait_for(task, 2)
    assert state.audio_dispatched.is_set() and len(h.n.state.tts) == 1
    assert not h.adapter._acknowledgements


async def test_failed_progress_never_releases_waiting_audio_actions(speaking):
    h, state = speaking
    state.auto, state.audio_tool = False, True
    task = asyncio.create_task(h.run())
    await asyncio.wait_for(state.started.wait(), 2)
    await asyncio.wait_for(state.audio_proposed.wait(), 2)
    state.playback_error = True
    state.release.set()
    await asyncio.gather(task, return_exceptions=True)
    assert not state.audio_dispatched.is_set() and h.n.state.tts == []


@pytest.mark.parametrize("kind,args,catalogue,required", [
    ("ordinary", {"action": "state", "entity_ids": ["media_player.test"]}, [], False),
    ("ordinary", {"action": "resume", "entity_ids": ["media_player.test"]}, [], True),
    ("ordinary", {"action": "turn_on", "entity_ids": ["switch.test"]}, [], True),
    ("ordinary", {"action": "set_light", "entity_ids": ["light.test"]},
     [{"entity_id": "light.test"}], False),
    ("ordinary", {"action": "set_light", "entity_ids": ["The lamp"]},
     [{"entity_id": "light.test", "name": "The lamp"}], True),
    ("onoff", {"operation": "turn_on", "entity_ids": ["light.test"]},
     [{"entity_id": "light.test"}], False),
    ("onoff", {"operation": "turn_on", "entity_ids": ["light.test"]},
     [{"entity_id": "light.test", "members": ["media_player.test"]}], True),
    ("onoff", {"operation": "turn_on", "entity_ids": ["light.missing"]}, [], True),
    ("unknown", {}, [], True),
])
async def test_audio_classification_never_uses_model_names_as_authority(
    native_esphome_voice, kind, args, catalogue, required,
):
    from custom_components.codex_assist.guest_control import GuestOnOffTool
    from custom_components.codex_assist.protected_devices import ProtectedDeviceTool

    if kind == "ordinary":
        tool = object.__new__(ProtectedDeviceTool)
    elif kind == "onoff":
        tool = object.__new__(GuestOnOffTool)
    else:
        tool = SimpleNamespace(name="codex_assist__guest_on_off")
    tool.reference_catalogue = catalogue
    assert module.audio_barrier_required(tool, args) is required
