"""Explicit, revision-pinned sentence grants; never general intent/script access."""

import hashlib
import json
import time
from dataclasses import dataclass, field
from typing import Any

from hassil.expression import Group, ListReference
from hassil.intents import Intents, WildcardSlotList
from hassil.recognize import recognize_all
from homeassistant.core import Context
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers import entity_registry as er

from .voice_acknowledgements import acknowledgement

CONF_SENTENCE_CALLS = "guest_sentence_automation_ids"
CONF_SENTENCE_REVISIONS = "guest_sentence_automation_revisions"
MAX_AUTOMATIONS = 32


def _automation(hass, entity_id):
    from homeassistant.components.automation import DATA_COMPONENT, AutomationEntity

    component = hass.data.get(DATA_COMPONENT)
    entity = component.get_entity(entity_id) if component is not None else None
    registered = er.async_get(hass).async_get(entity_id)
    if (
        not isinstance(entity, AutomationEntity) or not entity.is_on or not entity.available
        or registered is None or registered.disabled_by is not None
        or registered.platform != "automation" or registered.unique_id != entity.unique_id
        or not isinstance(entity.raw_config, dict)
        or str(entity.raw_config.get("id")) != entity.unique_id
    ):
        raise ValueError("Select an enabled native sentence automation")
    return entity, registered


def _revision(entity):
    return hashlib.sha256(json.dumps(
        entity.raw_config, sort_keys=True, ensure_ascii=True, allow_nan=False,
    ).encode()).hexdigest()


def _triggers(entity):
    config = entity.raw_config
    triggers = config.get("triggers", config.get("trigger", []))
    if not isinstance(triggers, list) or len(triggers) > 64 or "use_blueprint" in config:
        raise ValueError("Unsupported sentence automation")
    found = []
    for index, trigger in enumerate(triggers):
        if (
            not isinstance(trigger, dict)
            or trigger.get("trigger", trigger.get("platform")) != "conversation"
            or trigger.get("enabled", True) is not True
        ):
            continue
        commands = trigger.get("command")
        if isinstance(commands, str):
            commands = [commands]
        if (
            not isinstance(commands, list) or not 0 < len(commands) <= 32
            or any(not isinstance(s, str) or not 0 < len(s) <= 512 for s in commands)
        ):
            raise ValueError("Unsupported sentence commands")
        found.append((index, trigger, commands))
    if not found:
        raise ValueError("Select an automation with an enabled sentence trigger")
    return found


def sentence_grants(hass, selected):
    """Validate administrator selection and snapshot each complete automation."""
    if (
        type(selected) is not list or len(selected) > MAX_AUTOMATIONS
        or any(type(eid) is not str or not eid.startswith("automation.") for eid in selected)
        or len(set(selected)) != len(selected)
    ):
        raise ValueError("Invalid sentence selection")
    revisions = {}
    for eid in selected:
        entity, _registered = _automation(hass, eid)
        for _index, _trigger, commands in _triggers(entity):
            _intents(hass.config.language, commands)
        revisions[eid] = _revision(entity)
    return revisions


def _intents(language, sentences):
    intents = Intents.from_dict({
        "language": language,
        "intents": {"ApprovedSentence": {"data": [{"sentences": sentences}]}},
    })

    def wildcards(expression):
        if isinstance(expression, Group):
            for child in expression.items:
                wildcards(child)
        elif isinstance(expression, ListReference):
            intents.slot_lists[expression.list_name] = WildcardSlotList(expression.list_name)

    for intent in intents.intents.values():
        for data in intent.data:
            for sentence in data.sentences:
                wildcards(sentence.expression)
    return intents


@dataclass(repr=False)
class PreparedSentenceCall:
    """One-use capability for one chosen routine, not a retained voice admission."""

    hass: Any
    entity_id: str
    entity: Any
    registered: Any
    revision: str
    options: Any
    options_provider: Any
    request_current: Any
    expires: float
    variables: dict
    trigger_variables: dict
    context: Context
    used: bool = field(default=False, init=False)

    def current(self):
        try:
            options = self.options_provider()
            entity, registered = _automation(self.hass, self.entity_id)
            return (
                self.request_current() is True and time.monotonic() < self.expires
                and options is self.options
                and self.entity_id in options.get(CONF_SENTENCE_CALLS, [])
                and options.get(CONF_SENTENCE_REVISIONS, {}).get(self.entity_id) == self.revision
                and entity is self.entity and registered is self.registered
                and _revision(self.entity) == self.revision
            )
        except Exception:
            return False

    async def async_execute(self, transport_current):
        if self.used or not self.current() or transport_current() is not True:
            return None
        self.used = True
        variables = dict(self.variables)
        if self.trigger_variables:
            variables.update(
                cv.SCRIPT_VARIABLES_SCHEMA(self.trigger_variables).async_render(
                    self.hass, variables,
                ),
            )
        # No await before native admission. Never skip conditions or impersonate
        # the kiosk's privileged token owner; this is the administrator's grant.
        return await self.entity.async_trigger(
            variables, context=self.context, skip_condition=False,
        )


def prepare_sentence_call(
    hass, *, options_provider, request_current, text, satellite_id, context, expires,
):
    """Match only the selected native sentence triggers; no global trigger dispatch."""
    options = options_provider()
    selected = options.get(CONF_SENTENCE_CALLS, [])
    revisions = options.get(CONF_SENTENCE_REVISIONS, {})
    if (
        type(text) is not str or not 0 < len(text) <= 512
        or type(selected) is not list or not 0 < len(selected) <= MAX_AUTOMATIONS
        or type(revisions) is not dict
    ):
        return None
    matches = {}
    for eid in selected:
        try:
            entity, registered = _automation(hass, eid)
            revision = _revision(entity)
            for index, trigger, commands in _triggers(entity):
                for result in recognize_all(text, _intents(hass.config.language, commands)):
                    details = {
                        name: {"name": name, "text": slot.text.strip(), "value": (
                            slot.value.strip() if isinstance(slot.value, str) else slot.value
                        )}
                        for name, slot in result.entities.items()
                    }
                    key = eid, index, json.dumps(details, sort_keys=True)
                    matches[key] = entity, registered, revision, trigger, details
                    if len(matches) > 1:
                        return {"sentence_reply": "More than one allowed routine matches that."}
        except Exception:
            continue
    if not matches:
        return None
    (eid, index, _slots), (entity, registered, revision, trigger, details) = next(
        iter(matches.items()),
    )
    if revisions.get(eid) != revision:
        return {"sentence_reply": "That routine needs its guest sentence approval renewed."}
    safe_context = Context(parent_id=context.id)
    satellite = er.async_get(hass).async_get(satellite_id)
    device_id = satellite.device_id if satellite is not None else None
    trigger_data = {
        "platform": "conversation", "id": trigger.get("id", str(index)), "idx": str(index),
        "sentence": text, "details": details,
        "slots": {name: value["value"] for name, value in details.items()},
        "device_id": device_id, "satellite_id": satellite_id,
        "user_input": {
            "text": text, "context": safe_context.as_dict(), "conversation_id": None,
            "device_id": device_id, "satellite_id": satellite_id,
            "language": hass.config.language, "agent_id": "codex_assist",
            "extra_system_prompt": None,
        },
    }
    if "alias" in trigger:
        trigger_data["alias"] = trigger["alias"]
    call = PreparedSentenceCall(
        hass, eid, entity, registered, revision, options, options_provider,
        request_current, expires, {"trigger": trigger_data}, trigger.get("variables", {}),
        safe_context,
    )
    return {"sentence_call": call, "sentence_reply": acknowledgement(text)}
