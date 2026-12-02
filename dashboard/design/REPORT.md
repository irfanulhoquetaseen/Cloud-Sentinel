# CloudSentinel AL-1 design report

## 1. Summary

- Built a standalone, two-theme design system with a recognizable control-tower shell.
- Prototyped incident memory, agent detail, replay, and all three Settings tabs with synthetic data.
- Created three 16:9 pitch frames and revised their hierarchy and the wide dashboard layouts in Round 4.

## 2. Tools used

- Codex Cloud shell and Git for branch setup, builds, and tests. The Cloud Environment `environment_status` MCP tool verified the preview port.
- Playwright from the checkout, system Chromium in headless mode, and `@axe-core/playwright` for rendering, interactions, and accessibility.
- Python's HTTP server for the prototype, Pillow for screenshot contact sheets, npm for the existing web checkout, and Prettier 3.6.2 for the standalone source.
- The requested `frontend-design`, `unslop`, `no-ai-design-slop`, and `playwright` skills were absent from the installed skill directories. Tool discovery found no Playwright MCP. The visual review used the repository checklist and the brief's anti-slop rules.

The branch started from `origin/final-dev` at `a44dc49`. The supplied brief was pushed verbatim in `31810a0`. For the baseline, the existing mock API ran through Uvicorn on port 8010 because Cloud reserves 8000. Vite used its existing `CS_API_URL` override. [Brief](https://github.com/irfanulhoquetaseen/Cloud-Sentinel/blob/9faa9b3afb060aa60dc2d71c323f8d88473dee17/dashboard/design/BRIEF.md) · [Mock API](../../shared/mocks/mock_api.py) · [Vite configuration](../web/vite.config.ts)

## 3. Design decisions

The light palette starts with the current lavender canvas and sidebar. The dark palette uses the same lavender cast in its surfaces. Flat violet controls and focus rings carry the interaction color in both themes. Solid panels, hairlines, and a small neutral shadow replace the current gradient and the earlier glass treatment. Navigation uses a rail and visible selection line, keeping violet for actions and focus. Breaker states retain the same hue family in both themes. Destructive controls use a separate danger role. [Binding design contract](../../docs/DESIGN.md) · [Light redesign](../web/DESIGN.proposed.md) · [Prototype tokens](https://github.com/irfanulhoquetaseen/Cloud-Sentinel/blob/9faa9b3afb060aa60dc2d71c323f8d88473dee17/dashboard/design/tokens.css)

| Role | Light | Dark |
| --- | --- | --- |
| Canvas | `#F4F5FF` | `#161421` |
| Sidebar | `#FBFBFF` | `#191725` |
| Surface | `#FFFFFF` | `#1E1B2A` |
| Raised | `#EEEFFB` | `#29253A` |
| Primary text | `#191222` | `#F4F1FF` |
| Secondary text | `#4A4558` | `#D2CDE2` |
| Muted text | `#5F5A6E` | `#AFA8C2` |
| Hairline | `#DCDBE8` | `#3C3650` |
| Control outline | `#817994` | `#8C82A3` |
| Action and focus | `#6340CF` | `#BCAAFF` |
| Action hover | `#5130B5` | `#D3C7FF` |
| Action text | `#FFFFFF` | `#23173D` |
| Healthy text / fill | `#065F46` / `#E7F5EE` | `#83DFB6` / `#18392F` |
| Suspicious text / fill | `#92400E` / `#FCF0DF` | `#FFC587` / `#462F1D` |
| Paused text / fill | `#4338CA` / `#EDEAFB` | `#BAB5FF` / `#312951` |
| Probation text / fill | `#155E75` / `#E5F4F8` | `#91DCEA` / `#193B47` |
| Killed text / fill | `#9F1239` / `#FAEAF0` | `#FFAABC` / `#472437` |

Urbanist carries interface copy and headings. JetBrains Mono carries IDs, elapsed times, scores, costs, and telemetry with tabular figures. Both fonts are stored locally. The interface uses 12/14/16/20/28 px type anchors with larger type on the projector. Spacing uses 4/8/12/16/24/32/48 px, with 4 px controls and 8 px panels. Primary text on the panel surface measures 18.25:1 in light and 15.15:1 in dark. The lowest breaker badge text contrast is 6.30:1 in light and 7.11:1 in dark. [Typography and palette examples](https://github.com/irfanulhoquetaseen/Cloud-Sentinel/blob/9faa9b3afb060aa60dc2d71c323f8d88473dee17/dashboard/design/01-foundations.html)

Round 4 uses a labeled flow diagram to separate telemetry, control, and the brain’s supporting connections. The problem frame gives the retry count and API failure a clear focal point. The result frame distinguishes the synthetic savings and its attribution from the measured timing benchmarks. The 1920px dashboard uses the wide canvas for memory comparison, containment evidence, and settings guidance. The established palette and interaction flows carry through.

## 4. Pages

Baseline at 1920 × 1080 from the unmodified app. [Fleet](https://github.com/irfanulhoquetaseen/Cloud-Sentinel/blob/9faa9b3afb060aa60dc2d71c323f8d88473dee17/dashboard/design/shots/before/fleet.png) · [Agent Detail](https://github.com/irfanulhoquetaseen/Cloud-Sentinel/blob/9faa9b3afb060aa60dc2d71c323f8d88473dee17/dashboard/design/shots/before/agent-detail.png) · [Incidents](https://github.com/irfanulhoquetaseen/Cloud-Sentinel/blob/9faa9b3afb060aa60dc2d71c323f8d88473dee17/dashboard/design/shots/before/incidents.png)

The final screenshots use 1280 × 800 and 1920 × 1080. The pitch artwork maintains 16:9 within either viewport. The Alerts and Memory import captures open their corresponding tabs directly. Round 4 replaces the 22 affected captures. The other 26 recaptures matched the existing screenshots pixel for pixel.

| Page | What it shows | Final captures |
| --- | --- | --- |
| [Design prototype](https://github.com/irfanulhoquetaseen/Cloud-Sentinel/blob/9faa9b3afb060aa60dc2d71c323f8d88473dee17/dashboard/design/index.html) | Table of contents and persistent theme control. | [Light 1280](https://github.com/irfanulhoquetaseen/Cloud-Sentinel/blob/9faa9b3afb060aa60dc2d71c323f8d88473dee17/dashboard/design/shots/round-3/index-light-1280.png) · [Light 1920](https://github.com/irfanulhoquetaseen/Cloud-Sentinel/blob/9faa9b3afb060aa60dc2d71c323f8d88473dee17/dashboard/design/shots/round-3/index-light-1920.png) · [Dark 1280](https://github.com/irfanulhoquetaseen/Cloud-Sentinel/blob/9faa9b3afb060aa60dc2d71c323f8d88473dee17/dashboard/design/shots/round-3/index-dark-1280.png) · [Dark 1920](https://github.com/irfanulhoquetaseen/Cloud-Sentinel/blob/9faa9b3afb060aa60dc2d71c323f8d88473dee17/dashboard/design/shots/round-3/index-dark-1920.png) |
| [Foundations](https://github.com/irfanulhoquetaseen/Cloud-Sentinel/blob/9faa9b3afb060aa60dc2d71c323f8d88473dee17/dashboard/design/01-foundations.html) | Side-by-side palettes, five breaker states, type, spacing, radius, and elevation. | [Light 1280](https://github.com/irfanulhoquetaseen/Cloud-Sentinel/blob/9faa9b3afb060aa60dc2d71c323f8d88473dee17/dashboard/design/shots/round-3/01-foundations-light-1280.png) · [Light 1920](https://github.com/irfanulhoquetaseen/Cloud-Sentinel/blob/9faa9b3afb060aa60dc2d71c323f8d88473dee17/dashboard/design/shots/round-3/01-foundations-light-1920.png) · [Dark 1280](https://github.com/irfanulhoquetaseen/Cloud-Sentinel/blob/9faa9b3afb060aa60dc2d71c323f8d88473dee17/dashboard/design/shots/round-3/01-foundations-dark-1280.png) · [Dark 1920](https://github.com/irfanulhoquetaseen/Cloud-Sentinel/blob/9faa9b3afb060aa60dc2d71c323f8d88473dee17/dashboard/design/shots/round-3/01-foundations-dark-1920.png) |
| [Components](https://github.com/irfanulhoquetaseen/Cloud-Sentinel/blob/9faa9b3afb060aa60dc2d71c323f8d88473dee17/dashboard/design/02-components.html) | Panels, buttons, badges, tabs, input, table, agent node, toast, score, and feedback states. | [Light 1280](https://github.com/irfanulhoquetaseen/Cloud-Sentinel/blob/9faa9b3afb060aa60dc2d71c323f8d88473dee17/dashboard/design/shots/round-3/02-components-light-1280.png) · [Light 1920](https://github.com/irfanulhoquetaseen/Cloud-Sentinel/blob/9faa9b3afb060aa60dc2d71c323f8d88473dee17/dashboard/design/shots/round-3/02-components-light-1920.png) · [Dark 1280](https://github.com/irfanulhoquetaseen/Cloud-Sentinel/blob/9faa9b3afb060aa60dc2d71c323f8d88473dee17/dashboard/design/shots/round-3/02-components-dark-1280.png) · [Dark 1920](https://github.com/irfanulhoquetaseen/Cloud-Sentinel/blob/9faa9b3afb060aa60dc2d71c323f8d88473dee17/dashboard/design/shots/round-3/02-components-dark-1920.png) |
| [Agent detail](https://github.com/irfanulhoquetaseen/Cloud-Sentinel/blob/9faa9b3afb060aa60dc2d71c323f8d88473dee17/dashboard/design/10-agent-detail.html) | Beta’s verdict, telemetry, incident matches, and side-by-side memory comparison at 1920px. | [Light 1280](https://github.com/irfanulhoquetaseen/Cloud-Sentinel/blob/9faa9b3afb060aa60dc2d71c323f8d88473dee17/dashboard/design/shots/round-3/10-agent-detail-light-1280.png) · [Light 1920](https://github.com/irfanulhoquetaseen/Cloud-Sentinel/blob/9faa9b3afb060aa60dc2d71c323f8d88473dee17/dashboard/design/shots/round-4/10-agent-detail-light-1920.png) · [Dark 1280](https://github.com/irfanulhoquetaseen/Cloud-Sentinel/blob/9faa9b3afb060aa60dc2d71c323f8d88473dee17/dashboard/design/shots/round-3/10-agent-detail-dark-1280.png) · [Dark 1920](https://github.com/irfanulhoquetaseen/Cloud-Sentinel/blob/9faa9b3afb060aa60dc2d71c323f8d88473dee17/dashboard/design/shots/round-4/10-agent-detail-dark-1920.png) |
| [Incident replay](https://github.com/irfanulhoquetaseen/Cloud-Sentinel/blob/9faa9b3afb060aa60dc2d71c323f8d88473dee17/dashboard/design/11-incident-replay.html) | Scrubbable timeline, prior incidents, a local memory draft, and a wide containment summary. | [Light 1280](https://github.com/irfanulhoquetaseen/Cloud-Sentinel/blob/9faa9b3afb060aa60dc2d71c323f8d88473dee17/dashboard/design/shots/round-3/11-incident-replay-light-1280.png) · [Light 1920](https://github.com/irfanulhoquetaseen/Cloud-Sentinel/blob/9faa9b3afb060aa60dc2d71c323f8d88473dee17/dashboard/design/shots/round-4/11-incident-replay-light-1920.png) · [Dark 1280](https://github.com/irfanulhoquetaseen/Cloud-Sentinel/blob/9faa9b3afb060aa60dc2d71c323f8d88473dee17/dashboard/design/shots/round-3/11-incident-replay-dark-1280.png) · [Dark 1920](https://github.com/irfanulhoquetaseen/Cloud-Sentinel/blob/9faa9b3afb060aa60dc2d71c323f8d88473dee17/dashboard/design/shots/round-4/11-incident-replay-dark-1920.png) |
| [Similar incidents](https://github.com/irfanulhoquetaseen/Cloud-Sentinel/blob/9faa9b3afb060aa60dc2d71c323f8d88473dee17/dashboard/design/12-similar-incidents.html) | Ranked matches and loading, empty, disabled, and error states. | [Light 1280](https://github.com/irfanulhoquetaseen/Cloud-Sentinel/blob/9faa9b3afb060aa60dc2d71c323f8d88473dee17/dashboard/design/shots/round-3/12-similar-incidents-light-1280.png) · [Light 1920](https://github.com/irfanulhoquetaseen/Cloud-Sentinel/blob/9faa9b3afb060aa60dc2d71c323f8d88473dee17/dashboard/design/shots/round-3/12-similar-incidents-light-1920.png) · [Dark 1280](https://github.com/irfanulhoquetaseen/Cloud-Sentinel/blob/9faa9b3afb060aa60dc2d71c323f8d88473dee17/dashboard/design/shots/round-3/12-similar-incidents-dark-1280.png) · [Dark 1920](https://github.com/irfanulhoquetaseen/Cloud-Sentinel/blob/9faa9b3afb060aa60dc2d71c323f8d88473dee17/dashboard/design/shots/round-3/12-similar-incidents-dark-1920.png) |
| [Settings / Judge](https://github.com/irfanulhoquetaseen/Cloud-Sentinel/blob/9faa9b3afb060aa60dc2d71c323f8d88473dee17/dashboard/design/13-settings.html) | Read-only provider summary, model availability, and server-side routing guidance. | [Light 1280](https://github.com/irfanulhoquetaseen/Cloud-Sentinel/blob/9faa9b3afb060aa60dc2d71c323f8d88473dee17/dashboard/design/shots/round-3/13-settings-light-1280.png) · [Light 1920](https://github.com/irfanulhoquetaseen/Cloud-Sentinel/blob/9faa9b3afb060aa60dc2d71c323f8d88473dee17/dashboard/design/shots/round-4/13-settings-light-1920.png) · [Dark 1280](https://github.com/irfanulhoquetaseen/Cloud-Sentinel/blob/9faa9b3afb060aa60dc2d71c323f8d88473dee17/dashboard/design/shots/round-3/13-settings-dark-1280.png) · [Dark 1920](https://github.com/irfanulhoquetaseen/Cloud-Sentinel/blob/9faa9b3afb060aa60dc2d71c323f8d88473dee17/dashboard/design/shots/round-4/13-settings-dark-1920.png) |
| [Settings / Alerts](https://github.com/irfanulhoquetaseen/Cloud-Sentinel/blob/9faa9b3afb060aa60dc2d71c323f8d88473dee17/dashboard/design/13-settings.html?tab=alerts) | Delivery form, host-only receiver display, test response, and receiver checklist. | [Light 1280](https://github.com/irfanulhoquetaseen/Cloud-Sentinel/blob/9faa9b3afb060aa60dc2d71c323f8d88473dee17/dashboard/design/shots/round-3/settings-alerts-light-1280.png) · [Light 1920](https://github.com/irfanulhoquetaseen/Cloud-Sentinel/blob/9faa9b3afb060aa60dc2d71c323f8d88473dee17/dashboard/design/shots/round-4/settings-alerts-light-1920.png) · [Dark 1280](https://github.com/irfanulhoquetaseen/Cloud-Sentinel/blob/9faa9b3afb060aa60dc2d71c323f8d88473dee17/dashboard/design/shots/round-3/settings-alerts-dark-1280.png) · [Dark 1920](https://github.com/irfanulhoquetaseen/Cloud-Sentinel/blob/9faa9b3afb060aa60dc2d71c323f8d88473dee17/dashboard/design/shots/round-4/settings-alerts-dark-1920.png) |
| [Settings / Memory import](https://github.com/irfanulhoquetaseen/Cloud-Sentinel/blob/9faa9b3afb060aa60dc2d71c323f8d88473dee17/dashboard/design/13-settings.html?tab=import) | Drop area, sample CSV, import results, and guidance on duplicates and line errors. | [Light 1280](https://github.com/irfanulhoquetaseen/Cloud-Sentinel/blob/9faa9b3afb060aa60dc2d71c323f8d88473dee17/dashboard/design/shots/round-3/settings-memory-import-light-1280.png) · [Light 1920](https://github.com/irfanulhoquetaseen/Cloud-Sentinel/blob/9faa9b3afb060aa60dc2d71c323f8d88473dee17/dashboard/design/shots/round-4/settings-memory-import-light-1920.png) · [Dark 1280](https://github.com/irfanulhoquetaseen/Cloud-Sentinel/blob/9faa9b3afb060aa60dc2d71c323f8d88473dee17/dashboard/design/shots/round-3/settings-memory-import-dark-1280.png) · [Dark 1920](https://github.com/irfanulhoquetaseen/Cloud-Sentinel/blob/9faa9b3afb060aa60dc2d71c323f8d88473dee17/dashboard/design/shots/round-4/settings-memory-import-dark-1920.png) |
| [Pitch / The problem](https://github.com/irfanulhoquetaseen/Cloud-Sentinel/blob/9faa9b3afb060aa60dc2d71c323f8d88473dee17/dashboard/design/20-pitch-problem.html) | The ShopBD order lookup loop, API failure, and 14 attempts in 60 seconds. | [Light 1280](https://github.com/irfanulhoquetaseen/Cloud-Sentinel/blob/9faa9b3afb060aa60dc2d71c323f8d88473dee17/dashboard/design/shots/round-4/20-pitch-problem-light-1280.png) · [Light 1920](https://github.com/irfanulhoquetaseen/Cloud-Sentinel/blob/9faa9b3afb060aa60dc2d71c323f8d88473dee17/dashboard/design/shots/round-4/20-pitch-problem-light-1920.png) · [Dark 1280](https://github.com/irfanulhoquetaseen/Cloud-Sentinel/blob/9faa9b3afb060aa60dc2d71c323f8d88473dee17/dashboard/design/shots/round-4/20-pitch-problem-dark-1280.png) · [Dark 1920](https://github.com/irfanulhoquetaseen/Cloud-Sentinel/blob/9faa9b3afb060aa60dc2d71c323f8d88473dee17/dashboard/design/shots/round-4/20-pitch-problem-dark-1920.png) |
| [Pitch / Architecture](https://github.com/irfanulhoquetaseen/Cloud-Sentinel/blob/9faa9b3afb060aa60dc2d71c323f8d88473dee17/dashboard/design/21-pitch-architecture.html) | Directional telemetry, brain integrations, control API, and the executor’s return path to agents. | [Light 1280](https://github.com/irfanulhoquetaseen/Cloud-Sentinel/blob/9faa9b3afb060aa60dc2d71c323f8d88473dee17/dashboard/design/shots/round-4/21-pitch-architecture-light-1280.png) · [Light 1920](https://github.com/irfanulhoquetaseen/Cloud-Sentinel/blob/9faa9b3afb060aa60dc2d71c323f8d88473dee17/dashboard/design/shots/round-4/21-pitch-architecture-light-1920.png) · [Dark 1280](https://github.com/irfanulhoquetaseen/Cloud-Sentinel/blob/9faa9b3afb060aa60dc2d71c323f8d88473dee17/dashboard/design/shots/round-4/21-pitch-architecture-dark-1280.png) · [Dark 1920](https://github.com/irfanulhoquetaseen/Cloud-Sentinel/blob/9faa9b3afb060aa60dc2d71c323f8d88473dee17/dashboard/design/shots/round-4/21-pitch-architecture-dark-1920.png) |
| [Pitch / The result](https://github.com/irfanulhoquetaseen/Cloud-Sentinel/blob/9faa9b3afb060aa60dc2d71c323f8d88473dee17/dashboard/design/22-pitch-result.html) | Synthetic savings and per-action attribution beside the measured timing and scale benchmarks. | [Light 1280](https://github.com/irfanulhoquetaseen/Cloud-Sentinel/blob/9faa9b3afb060aa60dc2d71c323f8d88473dee17/dashboard/design/shots/round-4/22-pitch-result-light-1280.png) · [Light 1920](https://github.com/irfanulhoquetaseen/Cloud-Sentinel/blob/9faa9b3afb060aa60dc2d71c323f8d88473dee17/dashboard/design/shots/round-4/22-pitch-result-light-1920.png) · [Dark 1280](https://github.com/irfanulhoquetaseen/Cloud-Sentinel/blob/9faa9b3afb060aa60dc2d71c323f8d88473dee17/dashboard/design/shots/round-4/22-pitch-result-dark-1280.png) · [Dark 1920](https://github.com/irfanulhoquetaseen/Cloud-Sentinel/blob/9faa9b3afb060aa60dc2d71c323f8d88473dee17/dashboard/design/shots/round-4/22-pitch-result-dark-1920.png) |

## 5. Quality rounds

| Round | Findings and changes |
| --- | --- |
| 1 | Screenshot review found small projector type, a scrubber without event labels, and generic loading placeholders. Axe flagged four visible-name mismatches, invalid description lists, and a skipped heading level in replay states. |
| 2 | Enlarged projector text and metric sizes, added event markers and panel-specific skeletons, corrected description lists and headings, and fixed the theme and incident-match names. Axe still flagged the command palette trigger and agent-node names. The final match and last import result fell below the fold at 1280 × 800. |
| 3 | Removed the remaining accessible-name overrides so the shortcut and agent controls use their visible text. Compacted the two laptop layouts. The last match ends at 760 px and the last import result at 753 px. Reviewed all four viewport/theme sets and retained only this round and the baseline. |
| 4 | Replaced the architecture cards with a routed system diagram. Gave the retry count and savings total stronger hierarchy. Added the wide memory comparison, containment summary, and Settings guidance. The first wide Agent Detail capture cropped the memory panel. Tightening the metrics strip and match rows brought the complete panel into the 1920 × 1080 frame. Shortened one incident memory label after checking diagram text bounds. Reviewed both themes and retained the pixel-identical captures for unaffected views. |

## 6. DESIGN.md §8 checklist

| Check | Result | Note |
| --- | --- | --- |
| 1. Resolution | Pass | All ten pages had zero horizontal overflow at 1280, 1440, and 1920 px. |
| 2. Three-meter projector legibility | Fail | The 1920 × 1080 captures were reviewed on screen. Physical projector distance remains to be checked. |
| 3. Tokens | Pass | Colors come from `tokens.css`. Shared component spacing, controls, borders, and text sizes use tokens. |
| 4. Anti-slop | Pass | Prototype surfaces are solid with flat actions, hairlines, and functional icons. |
| 5. Icons | Pass | Lucide glyphs from the existing package. UI icons use 16 or 20 px with 1.5 stroke. Pitch and empty-state icons scale to their roles. |
| 6. Numeric type | Pass | Telemetry, numeric IDs, scores, times, and costs use tabular JetBrains Mono. |
| 7. Currency | Pass | Spend below $1 uses four decimals. Estimated savings of $132.12 uses two. |
| 8. Ground truth | Fail | The strict production rule requires live API data. The brief calls for mock-backed fixtures, and the prototype labels them as such. Measured pitch figures have a separate source. |
| 9. Spacing | Pass | Component gaps and padding follow the seven-step scale. |
| 10. Accent | Pass with brief override | Flat violet is the action and focus color. Cyan is reserved for the probation state. |
| 11. Loading | Pass | Layout-specific skeletons were reviewed for matches, replay, providers, alert controls, and import. Data fetching is simulated. |
| 12. Empty | Pass | Empty states explain what will appear and when. The matches panel also has a separate disabled state. |
| 13. Error | Pass | Error previews show the endpoint, HTTP status, detail, and Retry. Retry restages the local preview. |
| 14. Keyboard | Pass with brief override | Native controls have visible names or explicit labels. Tabs, dialog dismissal, the replay slider, and command search work by keyboard, with a 2 px violet focus ring. |
| 15. Projector capture in PR | Fail | Projector captures are in the branch. The brief excludes a pull request. |

## 7. Contract mapping

| Screen | Fields and behavior |
| --- | --- |
| Agent Detail | `AgentView.state`, `agent_id`, `spend_usd`, `budget_usd`, `usd_per_min`, `tokens_per_min`, `baseline.tokens_per_min.median` and loop score. The wide evidence panel also shows the mock node operation `lookup_order`. `VerdictRow.action`, `confidence`, `pattern`, `reason` and C3 `provider`. `MemoryRow.content` and `version`. |
| Similar incidents | C1 `MemoryDoc` agent, pattern, date, text, fix, and outcome. C2 `SimilarView.enabled`, `items`, `k`, `items[].score`, `doc_id`, and `postmortem_url`. Shows the best three and enables a post-mortem only where the URL exists. |
| Incident replay | Post-mortem timeline event kind, time, title, detail, and ref. C3 `provider` and `similar_incidents[].{doc_id,score,fix}` drive the verdict context and count. Two mock matches illustrate the requested replay case. The second is illustrative. The draft edits a known synthetic memory key locally. The wide containment panel derives its 30 s from the sample replay timestamps. |
| Settings / Judge | C2 `active` and `providers[].{name,configured,model,active}`. Provider status and model text are read-only. |
| Settings / Alerts | C2 `enabled`, `min_severity`, `webhook_host`, and `secret_set`. PUT accepts `webhook_url` as a replacement. Test feedback uses `ok`, `status`, and `error`. C4 defines the synthetic delivery event. The view displays only a host and signing status. |
| Settings / Memory import | `POST /v1/memory/import` is separate from C2. The file contains `agent_id`, `pattern`, `symptoms`, `root_cause`, `fix`, `outcome`, and `created_at`. Results show `imported`, `skipped`, and `errors[].{line,message}`. The example table is illustrative. Local import tests also use the real sample CSV. |
| Pitch | Problem evidence uses the beta mock verdict and alert. Architecture follows the telemetry and control path. Result uses mock ROI `saved_usd`, `interventions`, and `saved_by_action`. The 6.0 s, 20/20 runs, and 129 ms p95 values are separately sourced benchmarks. |

C3 provides a prose `fix`. A safe production prefill needs a structured key/value patch or a trusted existing heal proposal. C1 `text` contains the incident summary content but has no separate one-line summary field. The UI can shorten it for scanning. C2 intentionally returns only the configured webhook host. A blank replacement input preserves the current receiver. A match may have a null `postmortem_url`. Those rows remain useful as evidence and have no fabricated destination. [Contracts §§6, 8, 12](../../docs/CONTRACTS.md) · [Contract fields](../../shared/contracts.py) · [Sample history](../../telemetry/memory/examples/incident-history.sample.csv) · [Pitch numbers](../../docs/research/pitch-numbers.md)

## 8. Open questions for Alif and Taseen

- Alif, should AL-2 prefill only structured memory patches from approved heal proposals when the prior incident contains a prose fix?
- Taseen, should Settings explain how to persist the runtime alert configuration on the server after a successful save?
- Can the team check the pitch frames and the agent match table at the actual projector distance before the Figma handoff?

## 9. Next step

After design approval, the Figma handoff is the next review step. For AL-2, port the match card and replay callout through the existing React API client, resolve structured patch mapping, and keep the agent memory write and resume as separate actions. For AL-3, add `/settings` to the router, sidebar, and command palette, connect the three tabs to their endpoints, and carry over the state and keyboard checks. [Alif’s final-round tasks](../../docs/final-round/TASKS-ALIF.md)

## 10. Test results

- `python -m pytest -q` in the Round 4 validation returned **1 failed, 1,759 passed, 11 skipped, 35 deselected** in 112.31 s. It ran in a temporary copy of the base design commit because a tuning test regenerates tracked `brain/tuning.json`. The only failure was `infra/tests/test_docker_exec.py::test_pause_resume_kill_restart`. Direct `docker pause` reproduced the missing `cgroup.freeze` error on the managed daemon.
- Round 4 Playwright passed the keyboard, replay draft, alert toast, theme persistence, and CSV/JSONL import flows in both themes. Axe reported zero violations across 102 scans, including wide screens, alternate states, dialogs, and toasts. The four architecture captures also passed a targeted label-fit and axe recheck after the label change. The 26 unaffected screenshots matched their originals pixel for pixel. No page overflowed horizontally at 1280, 1440, or 1920 px.
- The existing web Vitest suite passed all 116 tests across 21 files in Round 3.
- The Git scope check found changes only in `dashboard/design/`.

From the repository root at the approved design commit, start the prototype with `python -m http.server 8501 -d dashboard/design`. Open `http://localhost:8501/` on the machine running that command. Use **Dark theme** to switch palettes and **Preview state** to review the screen variants. On Incident replay, **Use this fix** fills a draft for review. Use **Ctrl+K** and search for **Settings** to check the command palette.

## Implementation

AL-2 and AL-3 are implemented in `dashboard/web/` on `alif/al-2-al-3-ui`, based on `origin/final-dev` at `ee1d0f1`. The approved prototype and its captures are pinned to the design commit so this branch can carry the implementation report without duplicating the design assets. [Approved design](https://github.com/irfanulhoquetaseen/Cloud-Sentinel/tree/9faa9b3afb060aa60dc2d71c323f8d88473dee17/dashboard/design)

- **AL-2.** Agent Detail and Replay show up to three ranked matches with loading, empty, disabled, and retryable error states. A match with a post-mortem URL opens its archived report. Replay uses the recorded alert ID and the verdict at the selected time. **Use this fix** prefills a single-key edit in the existing working memory editor and focuses it. An operator still controls Save and Resume. C3 prose that cannot be mapped to a single-key edit remains available for manual review. Wide layouts show the memory comparison on Agent Detail and containment details when Replay has a recorded breaker action.
- **AL-3.** Settings is available from the sidebar and Ctrl+K. Judge shows read-only provider data. Alerts shows the stored host and signing status, saves receiver and severity changes, and displays the result of a signed test event. Memory import accepts CSV and JSONL, supports drag-and-drop, and shows counts and line-numbered errors. The sample CSV is available in the UI.
- **Design.** The implementation uses the approved light and dark color values, flat action controls, five breaker state colors, Urbanist, and tabular JetBrains Mono. The theme setting persists across pages and reloads. The existing dashboard shell, operational controls, and Replay timeline remain available.
- **API.** The selected base already implements the required production routes. The Python mock omits the memory import endpoint. The preview enables a typed fallback in the API client only after an import returns 404 and health reports mock mode. The fallback validates files locally, reports duplicates and errors, and identifies its results as a preview.

### Implementation verification

- `npm run build` passed. Vitest passed all 130 tests across 23 files.
- Playwright passed all 17 tests, including the AL-2 and AL-3 flows. Axe checked the routes, both themes, the post-mortem, and the draft and Settings interactions. Separate Chromium checks at 1280 and 1920 exercised the actual mock import fallback with the 20-row sample and found all 20 duplicates on retry.
- `python -m pytest -q` ran in a temporary copy with the web changes and returned **1 failed, 1,761 passed, 11 skipped, 35 deselected**. The dashboard build test passed. The single failure, `infra/tests/test_docker_exec.py::test_pause_resume_kill_restart`, reproduces with a direct Docker pause because the managed daemon lacks `cgroup.freeze`.

### Preview and manual checks

The Cloud preview runs Vite on port 8501. The mock API runs through Uvicorn on 8010 because Cloud reserves 8000. In a local checkout, the mock can use its standard port.

```bash
# From the repository root, terminal 1
python -m shared.mocks.mock_api

# From the repository root, terminal 2
cd dashboard/web
CS_API_URL=http://127.0.0.1:8000 VITE_MOCK_MEMORY_IMPORT=1 npm run dev -- --host 0.0.0.0 --port 8501
```

Open `/agents/beta` to inspect a match and use the fix to fill the editor. Open `/incidents` and pick the beta incident with a recorded alert to check its matches. The mock regenerates verdict timestamps on poll, so the Playwright replay test uses stable, synthetic timestamps for the alert and verdict. Press Ctrl+K, open Settings, switch tabs, and import the sample CSV. Use **Dark theme** to verify the other palette.
