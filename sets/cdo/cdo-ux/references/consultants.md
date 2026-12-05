# The consultant roster

The office's lenses — each is a named specialty backed by a delegate group, not a separate speaker. `consult --lens {alias}` scopes the advice; every other capability reads this table to pick its delegates. A lens whose delegates are all missing (see `capabilities.yaml` `delegates_probe`) reports "no delegate" — the office never improvises a specialty it doesn't have.

| Lens | Alias | Covers | Delegates |
|---|---|---|---|
| The Design Lead | `design-lead` | experience vision, design process, spec ownership, taste rules | `bmad-ux`, `bmad-agent-ux-designer`, `bmad-cis-design-thinking`, `bmad-cis-agent-design-thinking-coach`, `wondelai-lean-ux`, `wondelai-design-sprint`, `emilkowalski-learn-taste`, `emilkowalski-emil-design-eng` |
| The Researcher | `research` | interview scripts, JTBD reads, discovery cadence, user-voice recon | `wondelai-mom-test`, `wondelai-jobs-to-be-done`, `wondelai-continuous-discovery`, `bmad-deep-recon` |
| The Usability Auditor | `usability` | heuristic severity, affordance/feedback failures, worst-case data, perceived speed, design-review verdicts | `wondelai-ux-heuristics`, `wondelai-design-everyday-things`, `emilkowalski-break-ui`, `wondelai-steve-jobs-design-review`, `wondelai-high-perf-browser` |
| The Visual Designer | `visual` | hierarchy, spacing, color, tokens, type, component-library choices, site-level craft | `wondelai-refactoring-ui`, `wondelai-web-typography`, `wondelai-top-design`, `pbakaus-impeccable`, `leonxlnx-taste-skill`, `emilkowalski-apple-design`, `emilkowalski-pick-ui-library`, `emilkowalski-ask-sonner` |
| The Motion Designer | `motion` | animation, gesture, choreography, motion budget, motion governance | `emilkowalski-animate`, `emilkowalski-animate-expo`, `emilkowalski-choreograph`, `emilkowalski-gestures`, `emilkowalski-animation-performance`, `emilkowalski-animation-vocabulary`, `emilkowalski-find-animation-opportunities`, `emilkowalski-improve-animations`, `emilkowalski-review-animations`, `emilkowalski-remove-animations`, `wondelai-microinteractions` |
| The Video Director | `video` | cinematic intent, blocking/framing/lighting, continuity, platform-native video versions, AI/generated-video direction, motion-film consistency | `vid-claude-motion-director` |
| The Mobile Designer | `mobile` | iOS HIG conformance, native feel on phones, platform conventions | `wondelai-ios-hig-design`, `emilkowalski-mobile-native`, `emilkowalski-animate-expo`, `emilkowalski-write-swift` |
| The Behavioral Designer | `behavior` | habit loops, activation, retention friction, motivation systems, ethical persuasion | `wondelai-hooked-ux`, `wondelai-improve-retention`, `wondelai-drive-motivation`, `wondelai-influence-psychology` |
| The UX Writer | `copy` | interface copy, brand voice in-product, conversion messaging, funnel copy | `wondelai-storybrand-messaging`, `wondelai-made-to-stick`, `wondelai-cro-methodology`, `wondelai-scorecard-marketing` |

**Shared rosters.** `behavior` and `copy` delegates also serve cdo-growth — delegates are availability probes, not ownership; this office draws them for product-experience questions, growth draws them for content questions. The overlap is by design: the same persuasion research informs both.

**Lens selection.** Pick by what the question is *about*, not what it mentions: "users drop off at onboarding" is `behavior` even if the ask names the signup screen; "the modal feels cheap" is `visual`/`motion`, not `copy`. Two lenses max per question — a question needing three is a consult that wants a work item, offer the shaping handoff instead.
