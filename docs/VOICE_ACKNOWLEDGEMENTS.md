# Spoken progress acknowledgements

Development source only. The earlier native-announcement implementation was
physically rejected: the kiosk correctly replaced/aborted the active command to
play its announcement. That version was rolled back. Do not redeploy it.
The replacement below requires the private companion prototype; no APK is
installed by this work. Integration deployment/restart and device installation
each require separate approval.

Protected satellite requests may give a short spoken progress acknowledgement
after transcription and verified admission, alongside the slower model/control
stage. A finite wording heuristic selects **“Just checking that.”** for queries
or **“One moment.”** for other requests. It uses no model, private context,
device names or success claim. No chime is added.

## Scope

- The acknowledgement covers ordinary protected satellite queries and controls,
  for freshly recognised speakers and permitted guests.
- Selected native sentence automations reuse their existing pre-action TTS
  response with the same wording heuristic; they do not announce twice.
- Immediate local time/closing replies, permission refusals, forget/stop-listening
  replies and configured-question answers retain their existing single response.
- Ordinary progress requires the exact versioned companion interface, not the
  native ANNOUNCE feature. Legacy/unsupported devices retain their normal reply.
- The first prototype supports local kiosk playback only. External speaker
  routes that estimate completion do not advertise readiness. Their normal
  routing and volume controls are not changed.
- Typed conversations, other integrations' agents and non-enrolled satellites
  are not intercepted. No general announcement or script tool is exposed.

This does **not** shorten recording, speech detection or transcription. It also
does not acknowledge a request before its private STT proof has been checked.
The ordinary bounded policy/tool projection is prepared before the progress
stage. Model processing and known non-audio work run concurrently with media
preparation/playback; the acknowledgement's duration is not a mandatory pause
before understanding the command.

## Playback and authority

The adapter discovers exact response-capable native service definitions on the
enrolled entity's current ESPHome runtime. Definitions, argument order, service
identity and encrypted connection stay pinned. It exposes no service selector
or progress tool to the model and modifies no Core code.

The companion's native API restricts the following to the encrypted connection
currently subscribed to voice, with a response requested:

| Action | Arguments | Response |
| --- | --- | --- |
| `vs_progress_context` | none | `version: 1`, opaque `turn_id`, `ready` |
| `vs_progress_play` | `turn_id`, `playback_id`, `url`, `phrase` | matching IDs/version and terminal `status` |
| `vs_progress_stop` | `turn_id`, `playback_id` | matching IDs/version and `stopped` or `rejected` |

The kiosk creates a fresh unpredictable turn nonce for every capture/follow-up.
Ready means transcription and intent have started, the microphone is closed,
no answer/progress has been consumed, and playback is local. `phrase` accepts
only `query` or `action`; it is not arbitrary text. Codex creates a fresh
playback ID, synthesizes the corresponding constant with the normal pipeline
voice/format/cache and sends its resolved HTTP(S) media URL.

The kiosk reserves at most one receipt before awaiting the player. It neither
increments the turn generation on success nor consumes `_answerStarted`.
It sends no native announce-finished message and never calls the announcement
path. Early final-answer/streaming/run-end events also wait on a local barrier.
Only the matching player's actual completion yields `status: finished`.

Only finite acknowledgement audio runs in a child task. The model, permission
checks and all effects remain on the original task; no action authorization is
delegated to the audio task. The turn, entity/registry, encrypted connection,
selected pipeline and entry options remain pinned. The owner revalidates before
each model request, before tool calls and after playback. The original admission
deadline is not renewed. Existing tools keep their own per-effect checks.

An exact version/turn/playback-ID action receipt is required before final speech
or potentially audible actions. Generic native TTS callbacks cannot release
that barrier, arm a listening window or admit a queued sentence call. The final
reply remains separate normal TTS. The child is joined on every exit, including
bounded exact-ID audio cleanup; it never runs model work or household tools.

The audio barrier is conservative scheduling, not a permission grant. Read-only
ordinary-state queries and finite quiet controls on exact, ungrouped catalogue
targets (lights/fans, and typed thermostat/blind controls) may proceed during
speech. Aliases, groups, switches, media/music, timer effects and unknown tool
kinds wait. Existing selected sentence routines also retain their post-playback
handoff: their arbitrary configured actions cannot safely be presumed non-audio.

Unsupported/unready capabilities and media preparation failures before playback
fall back without retrying. Context discovery is bounded to two seconds; the
synthesis/playback stage to ten. Once submitted, any missing/mismatched/failed
receipt cancels the owner immediately, before waiting up to two seconds for
exact-ID cleanup. An old cleanup cannot stop a final reply or replacement turn.
The kiosk independently bounds progress, stops a timed-out or late-admitted
sound and ends a failed turn before releasing queued final events.

Quiet effects already admitted cannot be undone and are never replayed.
Disconnect, a replacement voice connection, genuine cancellation and policy
changes remain cancellations, never signals to rerun the command.

## Validation

The old mock announcement tests missed the real device's intentional abort.
The new Dart suite exercises the unchanged production session class through its
ports: it reproduces that abort and checks that the dedicated progress path
preserves the command and final-answer slot. Player hardware remains simulated.
Standalone execution replaces only the `flutter_test` import with `package:test`;
it does not substitute a fake session implementation.

HA contracts exercise native runtime/client/entity classes and Core's actual
ESPHome action-response parser, with simulated device/media/model/STT responses.
They cover fresh guest/child/owner scopes, concurrent processing, audio barriers,
receipt/schema mismatches, cancellation/timeout, cleanup, policy/key/registry
changes, finite replies and sentence non-duplication. See
[current results and limits](TESTING.md#spoken-progress-acknowledgements--source-only).

The companion also has Flutter catalogue/dispatch tests and Kotlin encrypted
owner/takeover E2E regressions. Full Flutter/Android compilation and those tests
require a development toolchain; a standalone Dart pass does not prove an APK
build. No physical playback, exact-live-HA compatibility or latency gain is
established. Minimum-version skips do not establish support.

Before activation, build/analyse/test the private companion and review signing
and installation separately. Back up and review the integration candidate,
validate and obtain restart approval. Then physically accept ordinary controls,
queries, sentence routines and configured questions, cancellation/disconnect,
one acknowledgement, no overlapping audio and no reopened microphone. Keep
recording/transcription latency and news-cache size as separate work.
