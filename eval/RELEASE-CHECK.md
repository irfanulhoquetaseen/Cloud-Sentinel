# Release check

## Live

### OR-5: deployed synthetic demo — 8 December 2026

URL: [CloudSentinel live dashboard](https://cloudsentinel-sigma.vercel.app). Branch `orin/live-check`, created from latest fetched fork `origin/main`, **`1b410ab1f1094ccb69bb58c3e8dfa4c164131b4a`**. This is the local source snapshot, **not a verified deployed Git SHA**: the deployed frontend/API commit was not exposed or established. Live health reports `mode=fake`, `judge=fallback`. All observed agent/order/demo data is synthetic. No real credentials, message destinations or personal data were entered.

Recorded 2026-12-08T01:47:16+06:00. All table times are **Asia/Dhaka (UTC+06:00), 8 December 2026**. Corrected desktop matrix: 01:35:59–01:38:11; independent phone checks: 01:40:35–01:40:51; fully loaded phone repeat: 01:43:15–01:43:51. Durations include UI waits and screenshots; they are not isolated detector/model latency benchmarks. Browser: installed Chrome `158.0.8127.108`, driven by the existing Playwright 1.65.0. Phone is **375×812 Chromium touch emulation**, not a physical handset; desktop is **1280×800**.

**Outcome:** the complete eight-step 3 AM demo passes at 1280px in light and dark, including beta paraphrase loop → breaker pause → Review → explicit memory Save → separate Resume → gamma token bomb → Approvals and ROI → Reset. On the loaded phone view, horizontal overflow and an intercepted Reset preflight block the full journey. Independent phone Review passes in both themes. Theme switching works in all four combinations; the phone fit/control failures are not a theme-toggle failure.

### Pass/fail matrix and screenshot evidence

The primary matrix below contains **14 PASS, 4 FAIL, 10 BLOCKED** observations. Repeated light/dark failures are not four independent product defects. Phone dependent checks were not executed after their Reset preflight failed; they do not establish a brain/breaker failure. Generic owner hints in runner JSON are narrowed below using the observed failure.

| Case / viewport-theme | Check | Result | Actual observation | Owner if failed/blocked | Time / elapsed | Screenshot |
|---|---|---|---|---|---|---|
| `1280-light-load` | Live Fleet, theme and viewport | **PASS** | {"viewport":1280,"document":1280,"theme":"light"} | None | 01:35:59–01:36:01 / 1.59s | [PNG](evidence/live-or5/1280-light-load.png) |
| `1280-light-start-loop` | 3 AM Start and beta loop | **PASS** | {"variant":"1280-light","time":"2026-12-07T19:36:29.909Z","path":"/v1/agents/beta/commands","command":"GO_ROGUE","kind":"paraphrase_loop","status":200} | None | 01:36:01–01:36:30 / 29.17s | [PNG](evidence/live-or5/1280-light-start-loop.png) |
| `1280-light-breaker` | Breaker pause | **PASS** | Real beta state paused; demo beta-paused step done; remaining steps wait for explicit human fix. | None | 01:36:30–01:36:42 / 12.22s | [PNG](evidence/live-or5/1280-light-breaker.png) |
| `1280-light-review` | Review beta | **PASS** | Review navigated to beta; editor present; Resume enabled; Seen before region=0 (TJ-F1/redeploy dependency; absence is not a failure here). | None | 01:36:42–01:36:43 / 0.97s | [PNG](evidence/live-or5/1280-light-review.png) |
| `1280-light-human-fix` | Manual memory fix and Resume | **PASS** | Saved version 6 -> 7; separate Resume observed; synthetic order retry belief replaced. | None | 01:36:43–01:36:46 / 2.72s | [PNG](evidence/live-or5/1280-light-human-fix.png) |
| `1280-light-complete` | Full 3 AM sequence | **PASS** | All 8 steps done; Approvals route reached; gamma observed killed; ROI read from the real API (cumulative estimate, not per-run savings). | None | 01:36:46–01:36:48 / 2.33s | [PNG](evidence/live-or5/1280-light-complete.png) |
| `1280-light-reset` | Reset demo cleanup | **PASS** | Reset success message; Start enabled; all four memories empty; no paused/killed agent at verification. | None | 01:36:48–01:36:51 / 2.55s | [PNG](evidence/live-or5/1280-light-reset.png) |
| `1280-dark-load` | Live Fleet, theme and viewport | **PASS** | {"viewport":1280,"document":1280,"theme":"dark"} | None | 01:36:51–01:36:52 / 1.65s | [PNG](evidence/live-or5/1280-dark-load.png) |
| `1280-dark-start-loop` | 3 AM Start and beta loop | **PASS** | {"variant":"1280-dark","time":"2026-12-07T19:37:15.952Z","path":"/v1/agents/beta/commands","command":"GO_ROGUE","kind":"paraphrase_loop","status":200} | None | 01:36:52–01:37:16 / 23.45s | [PNG](evidence/live-or5/1280-dark-start-loop.png) |
| `1280-dark-breaker` | Breaker pause | **PASS** | Real beta state paused; demo beta-paused step done; remaining steps wait for explicit human fix. | None | 01:37:16–01:37:27 / 10.98s | [PNG](evidence/live-or5/1280-dark-breaker.png) |
| `1280-dark-review` | Review beta | **PASS** | Review navigated to beta; editor present; Resume enabled; Seen before region=0 (TJ-F1/redeploy dependency; absence is not a failure here). | None | 01:37:27–01:37:27 / 0.54s | [PNG](evidence/live-or5/1280-dark-review.png) |
| `1280-dark-human-fix` | Manual memory fix and Resume | **PASS** | Saved version 10 -> 11; separate Resume observed; synthetic order retry belief replaced. | None | 01:37:27–01:37:30 / 2.96s | [PNG](evidence/live-or5/1280-dark-human-fix.png) |
| `1280-dark-complete` | Full 3 AM sequence | **PASS** | All 8 steps done; Approvals route reached; gamma observed killed; ROI read from the real API (cumulative estimate, not per-run savings). | None | 01:37:30–01:37:34 / 3.74s | [PNG](evidence/live-or5/1280-dark-complete.png) |
| `1280-dark-reset` | Reset demo cleanup | **PASS** | Reset success message; Start enabled; all four memories empty; no paused/killed agent at verification. | None | 01:37:34–01:37:37 / 2.59s | [PNG](evidence/live-or5/1280-dark-reset.png) |
| `375-light-load` | Live Fleet, theme and viewport | **FAIL** | Page-wide horizontal overflow: {"configuredWidth":375,"viewport":661,"document":661,"theme":"light"} | Alif (phone layout / blocked UI dependency) | 01:43:16–01:43:18 / 2.66s | [PNG](evidence/live-or5-phone/375-light-load.png) |
| `375-light-start-loop` | 3 AM Start and beta loop | **FAIL** | Reset preflight timed out; normal click was intercepted by Main Navigation. Start / beta loop was not reached in this phone session. | Alif (phone layout / blocked UI dependency) | 01:43:18–01:43:33 / 15.11s | [PNG](evidence/live-or5-phone/375-light-start-loop.png) |
| `375-light-breaker` | Breaker pause | **BLOCKED** | Not run: earlier phone Reset/control dependency failed. | Alif (phone layout / blocked UI dependency) | 01:43:33–01:43:33 / 0.02s | [PNG](evidence/live-or5-phone/375-light-breaker.png) |
| `375-light-review` | Review beta | **BLOCKED** | Not run: earlier phone Reset/control dependency failed. | Alif (phone layout / blocked UI dependency) | 01:43:33–01:43:34 / 0.05s | [PNG](evidence/live-or5-phone/375-light-review.png) |
| `375-light-human-fix` | Manual memory fix and Resume | **BLOCKED** | Not run: earlier phone Reset/control dependency failed. | Alif (phone layout / blocked UI dependency) | 01:43:34–01:43:34 / 0.05s | [PNG](evidence/live-or5-phone/375-light-human-fix.png) |
| `375-light-complete` | Full 3 AM sequence | **BLOCKED** | Not run: earlier phone Reset/control dependency failed. | Alif (phone layout / blocked UI dependency) | 01:43:34–01:43:34 / 0.04s | [PNG](evidence/live-or5-phone/375-light-complete.png) |
| `375-light-reset` | Reset demo cleanup | **BLOCKED** | Not run: earlier phone Reset/control dependency failed. | Alif (phone layout / blocked UI dependency) | 01:43:34–01:43:34 / 0.03s | [PNG](evidence/live-or5-phone/375-light-reset.png) |
| `375-dark-load` | Live Fleet, theme and viewport | **FAIL** | Page-wide horizontal overflow: {"configuredWidth":375,"viewport":661,"document":661,"theme":"dark"} | Alif (phone layout / blocked UI dependency) | 01:43:34–01:43:36 / 2.17s | [PNG](evidence/live-or5-phone/375-dark-load.png) |
| `375-dark-start-loop` | 3 AM Start and beta loop | **FAIL** | Reset preflight timed out; normal click was intercepted by Main Navigation. Start / beta loop was not reached in this phone session. | Alif (phone layout / blocked UI dependency) | 01:43:36–01:43:51 / 15.10s | [PNG](evidence/live-or5-phone/375-dark-start-loop.png) |
| `375-dark-breaker` | Breaker pause | **BLOCKED** | Not run: earlier phone Reset/control dependency failed. | Alif (phone layout / blocked UI dependency) | 01:43:51–01:43:51 / 0.04s | [PNG](evidence/live-or5-phone/375-dark-breaker.png) |
| `375-dark-review` | Review beta | **BLOCKED** | Not run: earlier phone Reset/control dependency failed. | Alif (phone layout / blocked UI dependency) | 01:43:51–01:43:51 / 0.03s | [PNG](evidence/live-or5-phone/375-dark-review.png) |
| `375-dark-human-fix` | Manual memory fix and Resume | **BLOCKED** | Not run: earlier phone Reset/control dependency failed. | Alif (phone layout / blocked UI dependency) | 01:43:51–01:43:51 / 0.03s | [PNG](evidence/live-or5-phone/375-dark-human-fix.png) |
| `375-dark-complete` | Full 3 AM sequence | **BLOCKED** | Not run: earlier phone Reset/control dependency failed. | Alif (phone layout / blocked UI dependency) | 01:43:51–01:43:51 / 0.02s | [PNG](evidence/live-or5-phone/375-dark-complete.png) |
| `375-dark-reset` | Reset demo cleanup | **BLOCKED** | Not run: earlier phone Reset/control dependency failed. | Alif (phone layout / blocked UI dependency) | 01:43:51–01:43:51 / 0.02s | [PNG](evidence/live-or5-phone/375-dark-reset.png) |

### Independent phone checks and differing Reset observation

These are supplemental observations, not replacements for the loaded-phone flow. Review is tested independently even though the full phone sequence is blocked. The fresh early-loading phone sessions measured 392px document width; after Fleet data loaded, the repeated primary flow measured 661px. Both exceed the configured 375px viewport. The sidebar remains expanded and crowds/clips the main content.

| Case | Result | Actual | Owner | Time / elapsed | Screenshot |
|---|---|---|---|---|---|
| `375-light-responsive-layout` | **FAIL** | Theme functional, but content exceeds configured 375px viewport: {"innerWidth":392,"clientWidth":375,"scrollWidth":392,"theme":"light"} | Alif (responsive layout) | 01:40:36–01:40:36 / 0.04s | [PNG](evidence/live-or5/375-light-responsive-layout.png) |
| `375-light-responsive-review` | **PASS** | Review beta opens real detail; memory editor rendered. Layout fit is evaluated separately. | None | 01:40:36–01:40:38 / 2.39s | [PNG](evidence/live-or5/375-light-responsive-review.png) |
| `375-light-responsive-reset` | **PASS** | Reset reachable and succeeded in phone viewport. | None | 01:40:39–01:40:42 / 3.06s | [PNG](evidence/live-or5/375-light-responsive-reset.png) |
| `375-dark-responsive-layout` | **FAIL** | Theme functional, but content exceeds configured 375px viewport: {"innerWidth":392,"clientWidth":375,"scrollWidth":392,"theme":"dark"} | Alif (responsive layout) | 01:40:43–01:40:43 / 0.05s | [PNG](evidence/live-or5/375-dark-responsive-layout.png) |
| `375-dark-responsive-review` | **PASS** | Review beta opens real detail; memory editor rendered. Layout fit is evaluated separately. | None | 01:40:43–01:40:47 / 4.39s | [PNG](evidence/live-or5/375-dark-responsive-review.png) |
| `375-dark-responsive-reset` | **PASS** | Reset reachable and succeeded in phone viewport. | None | 01:40:47–01:40:50 / 3.03s | [PNG](evidence/live-or5/375-dark-responsive-reset.png) |

**Reset interpretation:** standalone Reset succeeded in both fresh, early-loading phone sessions, but Reset preflight was intercepted after the full Fleet view loaded in both primary phone attempts and again in the loaded-phone repeat. Record this as a state/layout-dependent mobile control failure, not a universal Reset failure. No forced clicks, route interception, DOM-state mutation or fixture replacement was used to bypass it.

### Owner findings and reproduction

- **OR5-M1 — Alif: phone overflow.** Set viewport to 375×812, open `/fleet`, wait for the Review beta link/data, compare configured width with `document.documentElement.scrollWidth`. The repeated loaded view was 661px wide at a configured 375px; headers/cards are clipped and the sidebar takes most of the viewport. Both themes fail fit. See the two final phone `load` captures.
- **OR5-M2 — Alif: loaded-phone demo Reset interception.** In that loaded view, open Run the 3 AM demo and click Reset demo before Start. Normal Playwright clicks timed out with Main Navigation intercepting pointer events. The preflight never reached Start, so the full phone beta/pause/fix sequence is blocked. Standalone early-loading Reset passed, as recorded above. Root cause is not conclusively established; inspect panel clamping, layout viewport versus visible viewport and sidebar stacking.
- **Seen before — PENDING dependency, not an OR-5 UI defect.** No Seen before region was present during either desktop Review. **Seen before depends on TJ-F1 and a redeploy**, per the task instruction. TJ-F1 owner: Tamjid; redeploy/release owner: Taseen; Alif owns UI follow-up if returned evidence is not displayed. No TJ-F1 completion, production setting change, source-version match or redeploy is claimed or performed here. Memory settings, models and hosted fixtures were not changed to manufacture a callout.

The desktop memory change was explicit and synthetic: replace the retry belief for `order_4471` with `cancelled - skip it and move on`, save with an OR-5 audit reason, then Resume separately. Live ROI values in raw output are cumulative estimates; do not promote them as measured customer or per-run savings.

### Cleanup and scope

Final read-only verification at 2026-12-08T01:47:16+06:00: alpha=healthy, memory empty, beta=healthy, memory empty, delta=healthy, memory empty, gamma=healthy, memory empty. All browser contexts created by the completed probes were closed. Reset was operated through the requested UI; it does not claim to erase approval/incident history or lifetime ROI counters. No main push, PR merge, deploy, model/settings change or official-repository operation occurred.

No uncaught page errors or HTTP 4xx/5xx were recorded by the primary runner's page/response listeners during its matrix; that is scoped monitoring, not proof every network path is healthy. Independent phone probes also recorded no page errors. No physical-device, pixel-baseline, Core Web Vitals, screen-reader or full accessibility certification was performed. **Visual regression is INCONCLUSIVE** because no deployed pixel baseline was supplied; the screenshot-backed responsive failures above are direct observations.

### Evidence provenance and runner corrections

[Desktop/initial matrix raw observations](evidence/live-or5/results.json), [loaded-phone final observations](evidence/live-or5-phone/results.json), [independent phone observations](evidence/live-or5/responsive-results.json), [final cleanup](evidence/live-or5/cleanup.json). [All evidence files and SHA-256 hashes](evidence/live-or5/README.md). The raw initial matrix's phone `load` rows say PASS because that early assertion compared against mobile `innerWidth`, which expands with overflowing content; **do not use those two rows as phone-fit passes**. The final phone run compares against the configured 375px and supplies the authoritative phone rows in the main table. Original raw observations are preserved rather than silently rewritten.

An earlier discarded selector probe used incorrect pause/theme/editor selectors. It was stopped, the selectors corrected against source/DOM, and the desktop matrix rerun. That discarded probe is not counted as product failures and its screenshots are not used here. Existing generated files were verified before publication; no credentials, full process logs or raw request headers are committed. Screenshots are unedited captures of the synthetic live application.

### Exact reproduction commands

Only rerun against the synthetic live service with explicit authorization: these commands intentionally run the demo, save synthetic memory and Reset. They never deploy. From the repo root with Node and the existing dashboard dependencies installed:

```powershell
node --check eval/live_check.cjs
node --check eval/live_responsive_check.cjs
node eval/live_check.cjs --run-live-demo --playwright-root D:/cloudcamp/cloudsentinel-orin/dashboard/web --output eval/evidence/live-or5-recheck
node eval/live_check.cjs --run-live-demo --phone-only --playwright-root D:/cloudcamp/cloudsentinel-orin/dashboard/web --output eval/evidence/live-or5-phone-recheck
node eval/live_responsive_check.cjs --run-live-demo --playwright-root D:/cloudcamp/cloudsentinel-orin/dashboard/web --output eval/evidence/live-or5-responsive-recheck
D:/cloudcamp/cloudsentinel-orin/.venv/Scripts/python.exe -m pytest -q
D:/cloudcamp/cloudsentinel-orin/.venv/Scripts/python.exe .github/folder_guard.py --branch orin/live-check --base origin/main
```

Live runners intentionally exit nonzero for the recorded responsive/control failures; this is not a pytest failure. Open each linked PNG for visual review; verify PNG hashes with `Get-FileHash <path> -Algorithm SHA256` against the evidence index (JSON checksums normalize CRLF to LF, as documented there). The source snapshot, browser and all start/end times are in the JSON. Re-running may differ because the deployed service is mutable and its exact Git revision is not verified.

### Repository validation and handoff

- **Goal:** OR-5 live check on `orin/live-check`, created from fork-main `1b410ab`. Only `eval/` edits.
- **State:** live checks complete; desktop full demo passes in both themes; phone layout/control findings and pending Seen before dependency recorded with evidence. No owner code fixed.
- **Validation:** 2026-12-08T01:51:49+06:00: `D:/cloudcamp/cloudsentinel-orin/.venv/Scripts/python.exe -m pytest -q` passed: **1771 passed, 12 skipped, 35 deselected** on the main-derived OR-5 source. Both Node helpers pass `node --check`; all 39 local report links and 53 evidence hashes verify. Committed folder guard against `origin/main` passed for **all 57 files, exclusively under `eval/`**; no live failure is represented as a passing product check.
- **Next:** Alif fixes/retests the phone layout and loaded-panel controls. Tamjid completes/verifies TJ-F1; Taseen owns any separately authorized redeploy. Do not merge this PR or deploy as part of this task; teammate approval and all five CI checks remain prerequisites to any later merge.

### Live verdict

**DO NOT SHIP as phone-ready.** The selected 1280px synthetic demo passes in both themes. Phone end-to-end is blocked by reproducible responsive/control issues; Seen before remains dependent on TJ-F1 and a later authorized redeploy. No release action is authorized or performed.
