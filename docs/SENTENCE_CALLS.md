# Guest-allowed sentence automations

Development source only. No live automation, permission setting or deployment
is changed merely by this implementation.

## Administrator-owned grants

Under **Configure → Guest sentence calls**, choose up to 32 enabled native
automations with Home Assistant **Sentence** (`conversation`) triggers.
The selection is empty by default. Saving preserves unrelated options and
reloads this Codex entry.

Anyone speaking on this entry's enrolled protected satellites, including an
unknown guest, may invoke the selected routines. This is an explicit grant to
their configured outcomes, not general device/automation/script access. It does
not impersonate the kiosk token owner, a recognised user or the last speaker.
No device role is needed for a selected routine; unselected ordinary requests
retain their existing user/guest permission checks.

Review actions, called scripts, disclosed information and wildcard slots before
selecting an automation. A full briefing may disclose calendar and financial
information to guests; select it only if that is intended. Wildcard values are
guest-controlled input to the owner's configured actions. Changes inside called
scripts are not separately pinned. Already admitted native actions cannot be
undone by removing the selection.

## Matching and execution

- A private, one-use, verified STT handoff and current encrypted satellite
  admission are required before matching. Raw, forged and replayed text fails.
- Only selected native sentence triggers are matched using HassIL. Built-in
  public time/closing replies retain precedence. No global sentence-trigger
  processor, ordinary native intent dispatcher or unrestricted model tools run.
- Native sentence alternatives, optional words and wildcard slots are supported.
  Native trigger IDs, indexes, sentence text, slot details and satellite/device
  context are passed to the selected automation. Trigger-local variables are
  rendered with HA's native schema before conditions run. Context has no administrator
  user identity. The separate Voice Match-specific trigger is not part of this
  native-sentence selector.
- Multiple distinct matches are refused instead of choosing an arbitrary routine.
  Disabled/unavailable automations and disabled sentence triggers are not eligible.
  The whole automation's configuration is hashed on approval. Editing it requires
  renewed approval in options; reloading an identical configuration does not
  expand the grant.
- The acknowledgement says **“One moment.”**, not that actions have succeeded.
  The queued call waits for both actual TTS completion and successful completion
  of the owning native pipeline task. Idle/run-end alone is insufficient.
- Selection, configuration hash, registry/entity identity, pairing key, options,
  connection, original turn and the admission deadline are rechecked before
  a one-use handoff. A new turn, disconnect, expiry, cancellation or changed
  configuration invalidates a queued call. No uncertain call is automatically
  retried.
- Native `AutomationEntity.async_trigger(..., skip_condition=False)` preserves
  the automation's conditions and mode. It is not the service's default
  condition-skipping manual trigger. Once admitted, the native routine owns its
  execution; a later voice turn does not cancel actions already admitted.
- Bounded native conversation responses may be spoken only while the same
  satellite/turn is still idle and current. No private conversation history or
  speaker instructions are supplied to the automation, and the call does not
  append durable protected dialogue. Standard HA automation traces may contain
  the supplied sentence and slots.

## Example: direct news

The installation-specific automation is kept outside this public repository.
Its proposed sentence is **“give me the news”**. It uses the existing full
briefing script: morning before local noon, afternoon thereafter, including
explicit requests after 18:00. It is restricted to the intended satellite,
requires the satellite idle and playback script not running, and uses native
single mode.

No automatic evening offer is added, no old Alexa helper is pulsed, no generic
script tool is exposed, and no news version is automatically marked heard.
Existing arrival offers, cooldowns, playback routing and explicit delivery
confirmation remain separate.

## Validation and deployment

Synthetic tests use real native HA automations, HassIL matching, native conditions,
slots, transport/STT and TTS lifecycle fixtures; recognition, network and external
models are simulated. They do not prove physical audio/playback acceptance.
The cached current environment is HA 2026.10, not the installation's exact
2026.11 build. Minimum-version unsupported paths skip, not silently permit.

Integration deployment and a Core restart require separate approval. Creation
of the news automation and saving its guest selection also require approval for
their native editor activation/entry reload. No Voice Match app update is needed.
