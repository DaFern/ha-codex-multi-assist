# Architecture

The [combined integration](COMBINED_INTEGRATION.md) uses
an explicit module choice and entry-scoped lifecycle. Optional learning lives
under `learning/`, with its own paired entry, STT/agent dispatch and native launcher.
Codex runtime, token locks, request personalisation and AI Task remain separate.

Learning setup provides metadata-only endpoint suggestions, a final review, technical
readiness checks and entry-specific native Repairs flows. These administrative
surfaces do not enter the phone recording controller or transfer learning
authority to Codex. See the combined design for the pinned repair-API ownership
rules, stale-check protection and explicit personalisation guidance.

Codex Assist is a Home Assistant custom integration backed by Codex / ChatGPT access. It registers a native Assist conversation agent and a native AI Task provider.

```mermaid
flowchart LR
    Assist[Home Assistant Assist] --> Conversation[Codex Assist conversation agent]
    AITask[Home Assistant AI Task] --> Provider[Codex Assist AI Task provider]

    Conversation --> Runtime[Runtime and token coordinator]
    Provider --> Runtime
    Runtime --> Codex[Codex-compatible backend]

    Conversation --> Bridge[Home Assistant Assist LLM API]
    Bridge --> Exposed[Entities exposed to Assist]

    Codex --> Reply[Streamed conversation reply]
    Codex --> Search[Optional web search on the Codex search endpoint]
    Search --> Codex
    Codex --> TaskResult[Text, structured data, or generated image]

    Reply --> Assist
    TaskResult --> AITask
```

## Main components

### Inactive RBAC Assist foundation

See [RBAC_ASSIST.md](RBAC_ASSIST.md). A proposed versioned in-process RBAC oracle
and a fail-closed Codex consumer are under development. Neither is wired into
conversation handling; no restricted tablet/satellite route is enabled. Existing
voice account-binding and RBAC ingress denials remain unchanged. Protected context,
target-bound execution and administrator satellite ceilings are prerequisites,
not functionality provided by the oracle alone.

The context stage now has a versioned RBAC projection plus a Codex snapshot/model
envelope builder. It intersects kiosk/speaker read policies and native Assist
exposure, omits hidden fields, accepts only curated scalars and binds single-use
snapshots to the exact caller/voice turn. It sends no history, unrestricted live
prompt, rendered HA templates or executable tools. This is not wired into live
conversation handling; protected ingress and target-bound dispatch remain gates.

The inactive `rbac_execution.py` adapter now seals exact direct light/fan on/off
proposals to one caller/turn and registry identity. An entry-owned ledger consumes
them before awaits, and the native ServiceIntentHandler execution task rechecks
both policies/native permissions and current exposure before each exact service
admission. A request-local facade refuses argument broadening; no global HA handler
patch, arbitrary service bridge or unrestricted name re-resolution is used. Native
background timeout detachment is disabled. Revocation stops remaining targets, not
already-admitted integration I/O. Protected resolution, all live dispatch wiring,
result handling and ingress remain incomplete; the model still receives no tools.

The dormant protected ingress prototype now connects RBAC's explicit versioned
provider registry to `rbac_dispatch.ProtectedDispatcher`: original kiosk Context and
server source capability -> one-use task-bound admission -> same-task private STT
handoff and nonce verification -> fresh dual-policy context -> exact execution guard.
Caller/registration/key liveness is rechecked inside native admission. No setup or
network route registers this chain, no ordinary Assist denial is relaxed and no
model tools are enabled. Only structured exact on/off proposals are accepted;
authenticated transport/source adapters and protected native/model resolution remain
separate gates. Tests simulate authenticated server Contexts, not actual network login.

### Optional MCP read-only preview

See [MCP.md](MCP.md) for configuration, trust and compatibility limits. The options
flow stores independently enabled connections and definition-bound read approvals.
`mcp_client.py` provides bounded Streamable HTTP sessions without redirects, DNS,
proxies, retries or subprocesses. `mcp_tools.py` prepares request-local native LLM
tools only for currently eligible HA administrators. The synchronous native LLM provider
consumes that exact-context preparation, while every invocation independently
rechecks identity, current options and remote tool definitions. Remote annotations
alone are never authority. A recognized Voice Match v2 packet is eligible only when
its encrypted administrator-assigned profile owner equals the active HA caller;
ordinary admin policy is still checked and HA context is never impersonated. Legacy,
neutral/unassigned and mismatched packets are denied tools.
`mcp_history.py` binds native conversation ownership to the HA account/admin class,
starting a fresh supported native chat session after changes or lost ownership.
Native Assist controls and AI Task remain separate. This is issue #8's restricted
first milestone, not its full identity, per-user policy or write-approval design.

### Voice Match satellite access

`voice_acknowledgements.py` supplies finite progress speech for verified protected
requests concurrently with the model, using an owned/joined audio-only child
and an explicit versioned, encrypted companion progress interface, never a native
announcement. Exact turn/playback-ID action responses confirm intermediate audio;
untagged native callbacks cannot confirm it or finish the turn while it plays.
Model/policy/tool execution remains on the original task. Owner-side model/tool
hooks recheck scope and gate potentially audible effects until playback completes.
Clients without the exact interface retain ordinary operation without progress.
Sentence calls reuse their own native pre-action speech. See
[the scope and physical acceptance limits](VOICE_ACKNOWLEDGEMENTS.md).

`sentence_calls.py` is a default-off explicit grant to selected native sentence
automations. The dispatcher verifies/consumes the private STT handoff before
HassIL matching; a one-use revision-pinned capability crosses the completed
pipeline/playback boundary before native condition-preserving admission.
No global sentence processor, model script tool or administrator impersonation
is enabled. See [the grant and lifecycle limits](SENTENCE_CALLS.md).

`timer_http.py` is a separate finite, authenticated exact-ID touch-control route
for compatible kiosk clients. It uses the HA bearer account and a separate
versioned RBAC control oracle, not voice admission or a guest override. A
single-use nonce precedes fresh authorization; loaded enrollment, options,
registry, handler, manager and timer identity are rechecked synchronously before
the effect. There is no general service bridge or intent fallback. See
[the local protocol and release limits](EXACT_TIMER_CONTROLS.md).

`satellite_timers.py` adds fixed countdown controls only within a live protected
admission on a registered timer-capable ESPHome satellite. The tool resolves and
pins registry/device/native-handler identity itself; it does not give the whole
model loop a new device-context grant or discover general Assist tools. Core's
native intent timer engine and existing event handler own the countdown. Selection
is device-local before name/duration matching, never Core's global timer fallback.
Delayed commands and cross-device targeting are excluded. A bounded volatile
journal retains ended timer objects for native cancellation/dismissal events;
no native handlers are wrapped or replaced. Dismissal is a request, not proof of
physical silence. Remaining-time/list, pause/resume, bounded adjustments and local
cancel-all use the same exact native objects. Starting-duration selectors remain
separate from adjustment amounts. The complete non-empty native/RBAC household projection is
revalidated before every timer effect. See [timer boundaries](SATELLITE_TIMERS.md).
This addition remains development-only until separately installed and accepted.

`satellite_timer_targets.py` optionally binds the exact native ESPHome
`vs_list_timers` and `vs_cancel_timer` definitions on currently enrolled Kiosk
satellites. The separate versioned `timer_policy.py` client requires current
native/RBAC read/exposure for metadata and control for remote cancellation.
The model receives only permitted target references, not arbitrary service names.
The whole catalogue participates in continuation visibility and post-await
validation. A final batched read decision and synchronous metadata rebind avoid
per-target await races. Timer-bearing model rounds revalidate the complete frame
before sending it to the provider, including after token/model awaits.
A positive device-reported outstanding alert, unique among permitted
reporting targets, permits automatic stop; unknown/failed reporters and ambiguity
do not trigger fallback. Finished-alert cancellation uses an exact non-empty ID
and a checked read-back; active countdowns use Core's exact ID to avoid native
name/global matching. Remote pause/start/adjust are not exposed. Wider cancel-all
requires both explicit same-turn broad wording and the finite scope flag.
Explicit remote destinations/selectors must be present in this utterance;
an ambiguous result locks mutations until a fresh admitted user reply.
The native action boundary is version-sensitive and hardware acceptance remains open.

`room_music.py`/`room_music_options.py` provide bounded per-entry area-to-Music
Assistant routing preferences through the native options editor. The matched
conversation authorization and protected satellite dispatcher pass these preferences
to the shared music resolver (including the guest subclass). Explicit player
requests win; otherwise the room default is chosen before the old single/playing
player heuristic. A saved default outside current eligible candidates denies rather
than falling back. Routing configuration is never added to authority, allowlists
or unfiltered model context. Current native/RBAC and exact-player execution checks
remain unchanged. This feature is development-only until separately installed.

Modern satellite providers are loaded only after checking HA's typed tool results,
annotations, native API access and matching Probatio schema support. Shared constants
are independent of those providers, so ordinary Codex setup/conversation retains the
HA 2026.6 floor. Unsupported satellite turns return a denial before tool discovery;
they never fall back to ordinary Assist, guest authority or a service bridge. Provider
registration and the satellite options use the same capability boundary. None of
these checks relaxes RBAC's existing conversation/pipeline ingress denial.

Satellite requests split by current packet status. A confidently matched profile is
accepted only when its active enrolled HA account equals the user on the original
request `Context`. That turn uses Home Assistant's native Assist API and the separate
`codex_assist_music` API; Codex MCP and hosted web search are omitted. No account or
context is substituted. Native Assist exposure and the original context govern its
standard controls; the Music Assistant tool additionally checks the linked account's
per-player control permission, the entry allowlist, exposure and player availability.

Guest policy uses the additive `GUEST_POLICY_VERSION=1` RBAC interface and the selected
`guest_voice_role_id`, never a second entity/domain permission list. The administrator
selector receives only bounded restricted-role IDs/labels. Domain/entity grants,
denials, schedules and hidden fields stay in the existing compiled RBAC policy.
The separate guest action contract supports direct switch/light/fan on/off and fixed
Music Assistant controls without widening the legacy dual-account or satellite APIs.

`ProtectedSatelliteDispatcher.async_guest_turn` consumes the same one-use transport
admission and private post-admission STT handoff as exact dispatch. It supplies a
trusted server handler with a filtered prompt and scoped tools from `guest_control.py`.
The exact native on/off guard checks the whole batch and again in each native task.
Guest music reuses the fixed music tool and request-local search candidates with a
separate role checker, never a synthetic HA user. Scope expiry, source disconnect,
caller/key/role changes and callback completion revoke tool authority.

`kiosk_adapter.py` adds an opt-in, entry-owned, per-instance hook on existing
ESPHome satellite entities, without replacing their subscriptions or modifying Core.
It checks the exact native entity/runtime/client/connection, encrypted session
readiness, registry and configuration identity, selected Codex agent and paired STT.
Disconnect cancels STT/model/tool work and revokes leases. Closed hooks deny through
reload; a replacement may take over the exact hook. Native restoration requires
explicit de-enrollment and never overwrites a newer peer hook.

`protected_pipeline.py` runs native STT-only and TTS-only stages on the same task.
The native intent stage, pre-agent sentence triggers, ordinary conversation,
history, general Assist discovery and prompt templates are not entered.
`protected_model.py` buffers completed responses, permits only supplied fixed tools,
bounds rounds/calls/results, preserves original Context and uses the existing token
coordinator. Recognition selects own-user native/RBAC policy, never a kiosk ceiling;
neutral evidence selects only the configured guest role. Invalid evidence denies.
Projection authority is rechecked after model awaits before returning speech.

The supervised conversation follow-up separates the connection-scoped microphone
window (`protected_conversation.py`) from entry-owned persistent shared dialogue
(`protected_history.py`), not native conversation history.
Only canonical user/assistant text and bounded music candidates cross turns/restarts.
The original STT transcript subclass is converted to plain text before retention;
its private task-bound handoff never becomes memory. The model emits canonical
dialogue, and the adapter commits it through HA's private atomic Store only after the
post-handler policy recheck. Saved records retain hashed complete input-visibility
dependencies, channel/registry identity and participant attribution, never grants.
Each new participant sees only turns whose entire protected input visibility is
contained in their freshly permitted projection. Hidden turns remain available to
eligible participants; shared conversations do not inherit another person's authority.
Store writes are read back because Store may log a write error without raising.
Saved music candidates are consumed durably before an effect and independently
authorised by each new tool. Each next turn receives fresh tools and authority.
An owned native playback-finished
hook starts an eight-second idle timer; observed speech activity only cancels that
idle timer, never supplies identity. Silence disables device continuation and
cancels pending capture without starting a spoken reply loop.
Lifecycle teardown cancels the timer, not the saved dialogue. Silence and stop
phrases end listening without erasing context; explicit forget removes only
currently permitted records. The rolling dialogue has finite turn/message/byte
limits but no idle-age expiry.

`protected_interpretation.py` supplies a shared language-understanding policy for
all fixed non-security tools. The model receives bounded permitted room/alias
references from RBAC's additive `VOICE_REFERENCE_VERSION=1` projection, with
friendly-name/alias/location masks, exposure and read permissions enforced there.
Only static groups with all direct members currently readable are descriptive
references. Tools resolve unique exact aliases and expand those groups to exact
direct members; native per-target execution still authorises the entire batch and
each service admission. No group service handler or arbitrary room/service bridge
is enabled. Music speaker/room aliases use the same filtered catalogue.

References and the permitted current-room marker are included in history's
visibility dependencies and rechecked before tool handling and after model awaits.
An explicit opposite-direction proposal is rejected for the entire batch before
effects, with bounded model feedback requesting a corrected proposal or clarification.
This veto is not an intent parser or a permission grant. Natural/fuzzy inference
remains with the model; ambiguous/mixed/negated wording is not silently rewritten
by a keyword parser. Speech capture, VAD and recognition thresholds are unchanged.

The consolidated overhaul adds `protected_devices.py` backed by RBAC's finite
`voice_capabilities.py` contract. Neither tool arguments nor the model choose a
service/domain: fixed action mappings validate current features, numeric bounds,
device options, hidden fields and native/RBAC control before each exact effect.
Ordinary blind classes are explicit; door/garage/gate/unknown covers, locks,
alarms and arbitrary scripts/services remain excluded. Curated `readable_fields`
dependencies distinguish a permission change from a temporarily absent state
value, so ending playback alone need not erase permitted conversation continuity.
Compound calls share a request-local effect ledger and retain partial counts;
safe errors and typed acknowledgements replace silent schema failures and
first-success short-circuiting. Plain personality text is never Jinja-rendered.
The admission lifetime and complete-input privacy boundary remain enforced.

The supervised deployment is not general release acceptance. Native stage-controller tests use simulated
network authentication, external speech and model providers. A follow-up using real
ESPHome classes found that the instance-only hook did not follow replacements.
The explicitly approved redesign in `kiosk_lifecycle.py` intercepts the native
class constructor, filters by enrolled ESPHome entry, and installs the instance
guard synchronously before returning the new entity to platform setup. Old bindings
and work are revoked; closed owners keep replacements guarded during reload.
The replacement regression now passes rather than xfails. This is a class-wide
runtime patch, not a supported extension point or a Core-file/global-intent edit.
Cold-boot ordering before enrollment setup, socket authentication and physical
Kiosk acceptance remain release gates. Ordinary neutral
conversation requests still deny; no raw satellite IDs, serialized packets,
model-selected identities, ingress exceptions or general Assist forwarding grant access.

- **Config flow** handles Codex-style device-code sign-in. It stores OAuth tokens in the Home Assistant config entry and exposes integration options.
- **Model discovery** uses only visible model IDs returned for the signed-in account. An entry-scoped, in-memory cache survives temporary failures; a small, explicitly unverified fallback list is used only before a successful result.
- **Conversation agents** register the retained primary entity and independent
  managed personalities for Assist pipelines; each has its own settings/history
  while sharing the entry's sign-in. AI Task uses separate shared defaults.
- **AI Task entity** registers a native provider for text, structured data, supported image attachments, and image generation.
- **Runtime token coordinator** serializes refresh-token rotation per config entry. Concurrent Conversation and AI Task requests reuse the winning refresh instead of invalidating one another. The coordinator outlives entry reloads, so a request that is still refreshing keeps the lock that later requests wait on. Its in-memory model list and retry backoff also survive a reload. Reauthentication and reconfiguration still clear them.
- **Codex client** sends requests to the Codex-compatible service interface and normalizes its response stream. Text/tool and image streams share a completion reader. Success requires `response.completed`; EOF or `[DONE]` alone is not success. The reader stops at completion without waiting for the connection to close and preserves explicit backend error classifications. Text can stream before completion, but tool calls are held until completion so a truncated response cannot dispatch native actions. Each tool call comes from its completed `function_call` item in `response.output_item.done`, as in Codex CLI. Argument deltas and `response.function_call_arguments.done` are ignored. A completed call without a call ID, a name, or arguments that parse to a JSON object, or one that repeats an earlier call ID, fails the turn instead of running. An interrupted image stream fails even if it supplied a preview. Existing preview-image acceptance after completion is unchanged.
- **Native transcript state** retains completed provider output items for stateless replay. The state is deep-copy isolated and remains opaque to normal Home Assistant logs, listeners, and conversation traces, which receive only redacted metadata.
- **Hosted web search** is an explicit option. To avoid reported failures of the built-in search tool on the Codex backend, the client offers a `web_search` function and sends its calls to `alpha/search`, an undocumented endpoint also used by Codex CLI. This is a restricted query/direct-URL adapter, not an implementation of the CLI's complete search protocol. Each `stream_turn` invocation allows at most four search calls across four rounds, then removes the search tool for synthesis; a batch exceeding the remaining call budget or a search call after removal fails explicitly. A Home Assistant tool handoff ends that invocation. Search-only rounds stay inside the client: their text and annotations are withheld from visible output, while their complete ordinary function-call/output history, messages, and reasoning items are retained privately in `CodexNativeState`. That evidence is replayed after an HA tool handoff and on later user turns even when the final answer omits searched facts or URLs. In mixed search and HA rounds, HA tools take priority: search calls are not executed but receive explicit skipped outputs, preserving call/output closure and the round's reasoning. Consequently, search-enabled answer text waits for response completion while search remains available. Results use the Home Assistant country setting. Search text, including URLs, remains available to the model. Completed provider items retain their raw annotations for private replay. The integration does not extract citations or attach a separate Sources card. Native search-reference continuation and full-page extraction are not promised.
- **Assist tool bridge** maps model-requested device actions into Home Assistant's Assist LLM API. It does not call services directly.

## Assist conversation flow

### Optional Voice Match request context

See [VOICE_MATCH.md](VOICE_MATCH.md). An opt-in separate STT endpoint emits a
Fernet-encrypted context header bound to the utterance. The conversation owner
verifies expiry, nonce replay and exact current-turn association synchronously,
strips the header, and retains the original HA caller/permissions. For recognized
v2 requests it also requires the encrypted profile owner to match that active caller.
An absent, inactive, system, or mismatched account loses profile-only context and all
voice-triggered native/MCP actions; ordinary chat can continue without HA tools.
For an account match, preferences are appended literally after native base-prompt
rendering on every model/tool round; they are never executed as Jinja or applied to AI Task.

The sender's optional encrypted `speaker_name` supplies the matched
profile label as quoted per-request recognition context, even with empty style
preferences. V2 carries the assigned HA user ID encrypted; it is a match check, not
authentication or caller impersonation. Legacy packets remain unbound; neutral
packets reject a supplied name. Name changes also reset scope, and diagnostics still
omit names. See the recognised
names section in the connector guide for privacy and compatibility limits.

The bounded entry-scoped in-memory speaker runtime retains only current-scope
boundaries, not a private-history database. Model input is filtered by boundary
and agent, excluding later concurrent user turns; provider session/cache IDs vary
with scope. Continuity uses the HA-owned ChatLog conversation ID, including the
first request before the incoming ConversationInput has a conversation ID. Switching
speaker/agent/revision, expiry or loss of state starts fresh.
Neutral acoustic matches may retain the same active conversation's ordinary dialogue
only when the scope contains no tool calls/results or provider tool/search replay.
This does not inherit profile identity, preferences, account binding or tool authority;
account mismatches and positively recognized different speakers still start fresh.
Missing or forged metadata never selects another person's prompt.
Pairing keys are redacted from integration diagnostics. Acoustic recognition remains
fallible and does not establish who spoke; account binding prevents it from borrowing
another HA caller's existing permissions.

Request diagnostics correlate the sender, receiver and prompt composition by
a short hash of the random encrypted header. They report fixed outcomes/reasons,
numeric match metrics and instruction presence/application flags, never names,
profile IDs, keys, tokens, transcript or prompt text. A `prompt_prepared` record
does not establish provider receipt or model compliance. No runtime logging level
is changed; see [VOICE_MATCH.md](VOICE_MATCH.md#minimal-request-diagnostics).

### Optional speaker-aware automation dispatch

See [SPEAKER_AUTOMATIONS.md](SPEAKER_AUTOMATIONS.md). Verified request preparation
also returns an immutable per-turn profile snapshot. Explicitly configured native
`codex_assist.voice_sentence` triggers match literal sentences before model/tool
processing. HA runs the automation with the original caller context and can return
its conversation response directly. An exact-object, callback-lifetime registry
backs `codex_assist.speaker_is`; no global speaker sensor, public event, model
argument, user impersonation or direct service bridge is involved. Invalid packets
never dispatch; neutral packets cannot match a person. Matching action failure
does not fall through to the model or replay actions. Unmatched requests and AI
Task retain their separate paths. Acoustic identity is never authorisation.

### Standard request path

The native provider in `llm.py` supplements the Assist API with a generic read-only
attribute tool on HA 2026.8+. It is gated by API/request platform, not personality
IDs or profile counts. HA retains tool dispatch and caller context. Candidate
entities are filtered by current exposure and caller read permissions before native
name/alias matching; `entity_attributes.py` projects only bounded, explicitly
approved fields. It neither patches Core nor introduces a service bridge. See
[ENTITY_ATTRIBUTES.md](ENTITY_ATTRIBUTES.md) for units, privacy, version limits and
the distinction between scripted delivery and live model compliance.

The [Voice Match STT adapter](CLEAN_SPEAKER_STT_PROTOTYPE.md) connects
directly to the personalised Wyoming backend without registering a source entity.
Legacy configurations still wrap their explicitly selected Wyoming STT source.
Both paths bind the verified packet to an exact clean text object/owning pipeline
task and share the existing nonce cache and request preparation. Configure → Voice
Match defaults its setup toggle to enabled and preserves saved opt-outs; the STT
platform starts only after valid setup is saved (HA 2026.10+).
The direct transport verifies the advertised `voice-match-personal` service on
the actual request connection before sending audio. Discovery never proves key
pairing; every returned packet is verified separately. No retries or raw-header
fallback are added. Metadata-only probes refresh availability every thirty seconds.
Missing sources affect only the clean STT entity, not conversation or AI Task.
Entry unload/options reload invalidates adapters, clears pending packets/timers
and cancels tracked clean pipeline tasks through model completion. The nonce cache
is retained. The object/task handoff is not a documented upstream HA metadata API.

1. Home Assistant sends a voice or chat request through an Assist pipeline using `conversation.codex_assist`.
2. Codex Assist refreshes its stored Codex or ChatGPT token if needed.
3. Codex Assist sends the conversation to the Codex-compatible backend.
4. If Codex requests a Home Assistant tool call, Codex Assist waits for that backend response to complete, then maps the request into Home Assistant's Assist LLM API.
5. Home Assistant validates and executes the tool call using its normal exposed-entity controls.
6. When search is enabled, the integration asks the model to keep raw URLs, markdown links, and source blocks out of speech and use human-readable source names only, without guaranteeing compliance. Conversation responses have no separate Sources card. Custom API consumers no longer receive Sources metadata in `response.card`. The previously inspected stock Assist browser did not render it.
7. Codex Assist returns the final response to Home Assistant.

`_instructions_for_turn` appends conversation-only clarification guidance after
Home Assistant assembles the configured prompt, Assist LLM API context, template
values, and extra system prompt. Optional search speech guidance is included
alongside it. The model is asked to resolve ambiguous actions or targets before execution and to place one
concise, direct clarification question last, with language-appropriate question
punctuation and nothing after it. Ordinary answers, completed actions, and
cancellation should not acquire unnecessary closing questions.

This composition leaves config-entry prompts and chat-log system content unchanged.
Each request, including auth retries and native tool handoffs, appends the internal
guidance once. AI Task continues to use its existing instruction path. The guidance
is a model instruction, not an execution guard.

The domain-independent routing/result layer in [ACTION_CONTROL.md](ACTION_CONTROL.md)
first recognises supported commands with HA's native recogniser, then dispatches
only an existing authorised intent tool via ChatLog. Caller/exposure controls are
unchanged. Recognised device commands do not need model-generated success text.
Both native and model-requested tools use paired current-round result checks;
accepted/failed/partial/unconfirmed replies are integration-owned and do not claim
physical completion. The prepared receipt-first path uses `action_receipts.py` for
short personality acknowledgements without action/target evidence. Only hashed
style/model keys and generic receipts enter a bounded volatile cache. A cold style
has a two-second tools-disabled generation deadline; failure falls back to “Okay.”
No device-state verification blocks the receipt. Authorisation and normal command
dispatch still run before it; no control is detached to gain response speed.

`action_followup.py` owns failure-only background observation. Ordinary native
result IDs use `action_verification.py` with fresh exposure/caller-read checks.
Protected device results contain exact resolved IDs; `DeviceChecks` pins registry
identity and reads fresh RBAC/native projections through a separate short-lived
observer. It retains no execution admission or control tool. Guest-role/key changes,
lost read permission or identity changes suppress details. Only the originating
satellite can receive delayed speech, after its TTS/listening window ends and
feedback is checked again. A newer request, unload or disconnect cancels/drops it;
busy channels expire silently rather than being interrupted. Unavailable/mismatching
feedback is uncertainty, not physical proof of failure. Unsupported postconditions
do not trigger a false failure announcement. Phone/text has no delayed speech route.
Timer acknowledgements and queries retain their existing specific information.
Native query results can feed an otherwise normal
model answer, with tools disabled to avoid executing the recognised request twice.
Unknown sentences and unavailable intent tools retain the model path; this is not
a universal intent or semantic truth classifier. No arbitrary service bridge or
corrective action retry is added.

Model rounds are buffered until completion before handoff, dropping text that
precedes tools rather than speaking an unverified action confirmation. Ordinary
no-tool text and clarification survive but can start later. A late auth failure
after received text/calls remains non-retryable. Successful actions and failures
stop processing before a model final-speech round, so speech errors cannot replay
them. Typed native acknowledgement is distinguished from real hardware completion,
especially for covers, climate, scenes and scripts.

`conversation.async_get_result_from_chat_log` still supplies the result and
continuation flag. In the tested HA versions, the final assistant message triggers
continuation when its stripped text ends in `?`, ASCII `;` (U+003B), or fullwidth `？`.
Other punctuation, including Arabic `؟`, does not match. The integration preserves
the model's text and language, conversation ID, and history. It does not override
continuation flags, microphone settings, timeouts, or cancellation behavior.
Scripted contract tests establish this routing, not live model compliance or
physical satellite listening.

For stateless multi-turn requests, Codex Assist keeps completed provider output items in Home Assistant's in-memory chat log and replays them before later user or function-output items. This can include encrypted reasoning state and assistant message phase. The integration does not decrypt that state. Native state is removed from normal delta listeners, uses redacted debug formatting, and serializes as an item count rather than provider content in conversation traces.

Conversation and AI Task retain the existing single auth-refresh retry only
while the current stream invocation has not delivered text or tool deltas to
its caller. Hidden search-round output and raw response items do not prevent
that retry.
An auth failure after delivered output keeps its authentication classification
but cannot trigger replay. Incomplete streams have no automatic retry, and
failed streams do not publish completed native transcript state. Text already
streamed to a listener cannot be retracted.

Each backend response has a private text ledger. Message IDs and output indices
identify the same record, and content indices distinguish its text parts.
Completed assistant message items can supply missing text or an exact missing
suffix. Recovery preserves whitespace, excludes explicit commentary, and fails
on conflicting identities, divergent text, or insertion before text already
delivered. Anonymous text can be reconciled only in a single-message,
single-part response. Repeated identified completions do not repeat speech.
The ledger retains transitions between delivered text parts, coalescing only
adjacent chunks of the same part. Once delivery leaves a message or content part,
that message or part cannot resume, even when output indices are absent. The
existing parts dictionary identifies prior delivery, so transition history is
bounded by distinct delivered parts. Known numeric ordering is checked on new
transitions and alias binding, even when completion supplies no missing suffix.
The ledger does not recover from `response.completed` snapshots. Recovered text
passes through the existing search-round buffer and still requires response
completion.

The shared Conversation and AI Task adapter rejects successful exhaustion with
neither nonblank text nor an allowed tool handoff, before publishing native
state. Neither successful nor failed conversation responses attach a Sources card.

Replay keeps whole user turns within the existing 24-item input limit. Older
turns are dropped as complete groups, including their search and HA tool pairs.
If the current turn alone exceeds that limit, the owner fails explicitly rather
than dropping evidence, splitting tool pairs, or stripping reasoning. Search
retention does not implement the CLI's encrypted search-output or ref-ID protocol.

### Conversation error boundary

Known action results use the shared tools-disabled personality reply described in
[ACTION_CONTROL.md](ACTION_CONTROL.md#personality-aware-acknowledgements). Outcome
classification remains deterministic. Accepted controls use the brief cached
receipt path; failed/partial/unconfirmed results use the factual reply path.
For that path, the selected profile writes the entire reply
without a required stock sentence. Structural validation cannot prove the prose's
meaning; instructions constrain it to the recorded outcome. No raw tool/exception payload is sent into this
isolated request and no additional actions or search tools are available. Generation
failure keeps the original factual outcome; it does not retry an action or pretend
that an accepted operation failed because its acknowledgement could not be styled.

The conversation owner maps caught exceptions to fixed speech locally. Only
`_start_reauth_result`, which starts reauthentication, selects "Codex Assist needs
attention in Home Assistant." Rate-limit exceptions select "Codex Assist cannot
process this request because of an account or usage limit." Other caught failures,
including authentication failures without reauthentication, select "Sorry, I
couldn't complete that." Attachment and history-limit validation failures also use
this generic response. More detailed speech based on typed validation errors is a
separate follow-up. The shared validators and AI Task error formatter are unchanged.

Conversation-owned failure logs contain a fixed stage, the exception class,
fixed retry and reauthentication decisions, and the innermost integration filename
and line number from the caught exception's traceback. External frames and exception
chains are not reported. The location is `unknown` if no integration frame exists.
The validation catch uses `request_preparation_or_tool_processing` because it also
covers input preparation. Logs omit exception messages, formatted tracebacks, source
text, locals, absolute paths, response bodies, and URLs. Existing catch boundaries,
cancellation propagation, refresh limits, and reauthentication actions are
unchanged. A failed final synthesis does not replay completed native actions.

Each conversation request appends short-error guidance after the configured
prompt and HA context, alongside optional search speech guidance. It asks the model
to omit unsolicited diagnostics, error codes, request IDs, HTTP details, stack
traces, and reporting instructions. Explicitly requested troubleshooting remains
allowed. This is prompt guidance, not an output filter. Model-generated text,
already streamed text, and HA-native errors converted into tool results can
still contain details. Framework-owned `ConverseError` results pass through
unchanged. This boundary does not promise secrecy across all HA logs or traces.

## AI Task flow

1. Home Assistant sends an AI Task request to the Codex Assist AI Task entity.
2. For data-generation tasks, Codex Assist translates the instructions and supported image attachments into Codex-compatible input items.
3. If Home Assistant supplies a structure, Codex Assist sends it as a native JSON Schema response format and validates the returned data against that structure. Hosted web search stays disabled for this path to preserve structured output.
4. For image-generation tasks, Codex Assist requests an image using the configured quality and size.
5. Codex Assist returns text, structured data, or generated image bytes through Home Assistant's native AI Task result types.

Normal Assist conversation surfaces may not expose an upload button even though Home Assistant chat-log objects can carry attachments internally. Use AI Task surfaces that advertise attachment support when testing native attachments.

The shared attachment reader returns `list[tuple[str, bytes]]` through HA's executor.
It ignores non-image MIME types and raises a fixed `ValueError` if an image has no
path, cannot be read, or exceeds 10 MiB. OS errors have suppressed exception chains
so owner logs do not expose filenames. The four-image count, 20 MiB aggregate limit,
bounded reads, and file-growth checks apply before conversion returns any images.
Both AI Task owners and the conversation owner report rejection before a model request.

User turns with blank instructions are omitted by the existing converter, including
their attachments. This change does not add support for image-only blank turns.

History conversion selects whole turns within the 24-item limit before reading
images. Discarded attachments are never opened. Retained attachments follow the
same rejection rules, and complete native reasoning and tool groups stay together.

## Authentication failures

`CodexAuthClient` owns transport and response validation for all four auth POSTs.
HTTP transport errors, malformed JSON, non-object responses, and invalid required
credential fields become `CodexAuthTemporaryError`. Credentials must be nonempty
strings. Messages omit response bodies and credentials, and translated transport
and JSON exceptions suppress their raw traceback chains.

Polling HTTP 403 and 404 remain pending. Refresh HTTP 400, 401, and 403 require
reauthentication. A successful refresh can omit `refresh_token` or return null
or a blank string to retain the previous token. A non-string replacement value
fails before persistence.

The coordinator retains a still-valid access token after a temporary proactive
refresh failure. An expired or already rejected token cannot use that fallback.
Temporary failures preserve stored credentials and report discovery as unavailable,
with cached models retained. The auth boundary adds no automatic retries.

## Model discovery lifecycle

First setup completes device-code sign-in before model selection. Authenticated
discovery is refreshed when options open and every six hours while the entry is
loaded, independently of Assist requests. The periodic callback is cancelled on
unload. Options and periodic discovery resolve and refresh credentials through the
same token coordinator as conversation and AI Task. An HTTP 401 triggers at most
one coordinated refresh and retry.

Each entry caches only model IDs in memory. Results are immutable, concurrent
refreshes are coalesced, successful requests are debounced for 30 seconds, and
failed requests have a 60-second retry backoff. Reauthentication and reconfiguration
clear the cache and invalidate any in-flight result from the previous sign-in.
Successful empty lists remain empty; malformed responses, HTTP errors, and network
failures are distinguished from successful discovery. Cached results and fallback
suggestions are labeled in the form.

The first discovered model in the account’s priority order is preselected for new
setups. Existing models are never changed by discovery:
an absent saved model remains as an explicitly labeled saved choice. The runtime
does not switch models or replay device-control requests after a model rejection.
Image-generation model choices remain a separate curated set. See
[MODEL_DISCOVERY.md](MODEL_DISCOVERY.md) for user-facing behavior.

## Schema conversion compatibility

Assist tool parameters and structured AI Task output use the converter exposed
by Home Assistant's LLM helper. Home Assistant 2026.9 uses Probatio's
`to_openapi`; older supported versions use `convert` from voluptuous-openapi.
Home Assistant 2026.10 no longer exposes a converter on the helper, so Codex
Assist then falls back to `probatio.to_openapi`, which Home Assistant core calls
directly. The helper lookups come first, so an older release with Probatio also
installed still uses its own converter.
The converter must match the helper's serializer and unsupported-value sentinel,
even when both libraries are installed. Home Assistant supplies the matching
library; Codex Assist does not install a separate schema converter.

## Tool-result compatibility

Conversation and AI Task replay share the chat-log conversion path. On HA
2026.10 and newer, it reads `ToolResultContent.result.data`. Older supported
versions expose the same payload as `tool_result`. Codex receives the data
as JSON in `function_call_output`, not the Home Assistant wrapper. Both paths
use Home Assistant's serializer for values such as states and timestamps.

## Prompt caching and usage

With the optional Voice Match connector enabled, active conversation scope salts
the provider session/cache ID as described above. Scope changes may reduce cache
hits; no live cost/cache benchmark is claimed for that experimental path.

Like Codex CLI, every Responses request carries a `session_id` header and a
matching `prompt_cache_key`. The value is a UUID derived from the config entry
ID, so it stays the same across conversations, AI Tasks, auth retries, and
restarts, and it does not reveal the entry ID. A live probe found that the
backend reused the cached prompt prefix (system prompt, exposed-entity context,
and tool definitions) only when the header was present. With it, about 97% of
a 6,300-token Assist prompt came from the cache, including on the first turn of
a new conversation and after a 10-minute gap. The backend's caching rules are
not a public contract and may change.

Each completed response logs its token usage at debug level for the
`custom_components.codex_assist.codex_client` logger: input, cached input,
output, and reasoning tokens. The log line contains counts only.

## Security boundary

Codex or ChatGPT may suggest an action, but Home Assistant remains the execution boundary. Device control goes through Home Assistant's Assist LLM API and is limited to entities exposed to Assist.

Prompts, conversation context, supported AI Task attachments, and hosted-search requests leave the Home Assistant instance when the corresponding feature is used. See [../SECURITY.md](../SECURITY.md) for the full data and control boundaries.

## Intentional non-goals

Codex Assist should not:

- add a custom raw Home Assistant service-call bridge;
- bypass Home Assistant's Assist exposure model;
- require users to expose every entity in their Home Assistant instance;
- add a separate attachment-upload service;
- run a separate always-on local Codex server;
- store screenshots, device codes, access tokens, refresh tokens, cookies, or private Home Assistant URLs in the repository.

## Upstream compatibility

Codex Assist follows the authentication approach used by the official OpenAI Codex CLI. The downstream Codex service interface is not presented as a stable public API contract for third-party Home Assistant integrations. Compatibility may change with upstream Codex updates.
