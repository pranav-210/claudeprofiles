# Web Mode — Chrome DevTools MCP (shared instructions)

When the Director passes this block, you are in **Web Mode** (`--web`). You MUST perform **live
browser testing** — static code review alone is insufficient for UI/runtime findings.

## Prerequisites & tool discovery

- MCP server: `chrome-devtools` (installed by `install.ps1` / `install.sh`). Node.js 18+ on PATH.
- **Read the MCP tool schemas from the running server before calling anything.** Tool names vary
  by server version — treat the tables below as *capabilities to find*, not guaranteed names. Do
  not call a tool you have not confirmed exists.
- Target URL + auth notes come from the Director's Web Context block.

If the MCP server is **unavailable**, do NOT emit a product defect. Return your normal JSON with
an entry in the top-level `blockers` array (`title: "chrome-devtools MCP unavailable"`,
`impact_on_coverage`, `needed_to_resolve: "run install, restart IDE"`) and fall back to static
analysis for `issues_found`, tagging each `verification_method: static-inference`.

## Environment safety gate (before ANY state-mutating or destructive action)

Confirm the target is a **disposable / non-production** environment before you delete records,
submit payments, send real emails, or inject failures. If you cannot confirm it is safe:

- Restrict yourself to **read-only** interactions (navigate, snapshot, inspect).
- Record a blocker: "could not confirm non-production target; destructive scenarios skipped".

State-mutating personas (chaos, exploratory destructive flows) run **after** read-only personas
when sharing a backend — browser-session isolation via `new_page` does **not** isolate backend
state, so failure injection can corrupt what other personas observe.

## Baseline before you touch anything (mandatory)

1. Navigate to the target; confirm it responds. If unreachable, record a blocker — do not invent UI.
2. Capture **console + network state now** (before interacting). This is your baseline.
3. After every user action, diff against the baseline: new console errors? new 4xx/5xx? duplicate
   requests? A pre-existing error attributed to the feature under test is a false positive.
4. Filter noise: favicon 404s, third-party analytics/extension warnings are not product defects.

## Core browser workflow (find the real tool names on the server)

| Goal | Capability to find |
|------|----------------|
| Open / isolate session | navigate, new page/tab |
| Interact | click, fill, fill form, type, press key, hover, drag, upload file |
| Observe UI | snapshot (a11y/DOM tree), screenshot |
| Console | list console messages, read a message |
| Network / API | list network requests, read a request/response |
| Performance | start/stop performance trace, analyze trace insight |
| **Throttling** | emulate CPU, emulate network (offline / slow-3G) — needed by chaos, performance, compatibility |
| **Dialogs** | handle dialog (accept/dismiss confirm & alert) |
| Viewport / device | resize page, emulate device/viewport |
| Script probes | evaluate script (computed styles, storage, memory) |
| Wait for async | wait for selector/condition |

> Do **not** assume a Lighthouse tool exists — the standard chrome-devtools MCP exposes
> performance tracing/insights, not a Lighthouse audit. Use trace insights for perf, and
> `evaluate_script` on computed styles for contrast/reflow checks.

## Form fuzzing (high-yield, run on every form in scope)

Submit a small hostile-input corpus into each field and observe validation + persistence:
empty, very long (2048+), unicode/emoji, leading/trailing spaces, injection-shaped strings,
boundary numbers, wrong types. Confirm client validation, server response, and read-back state.
(See `heuristics.md` §5 for the full value lists.)

## Evidence rules

- Base `issues_found` on runtime evidence: console text, HTTP status, visible broken state, trace
  metrics — captured, not guessed. Set `verification_method: observed-in-browser`.
- Every issue's `location` uses `url` + `action_trace` (the ordered steps that produced it).
- Name evidence captures as `<persona>-<issue-id>-<step>` so the Director can trace each finding
  to its capture. List them in `coverage` and reference the id in the issue.
- For visual/UX defects, capture a screenshot and reference it.
- After destructive/chaos scenarios, verify recovery with a fresh navigation and confirm actual
  persisted state (read-back or DB), not just the UI, before claiming corruption.

## Auth-failure protocol

If login fails, **stop** — do not retry repeatedly (account-lockout risk). Record a blocker with
the observed failure and what credentials/steps would unblock.

## Parallel sessions & load

In parallel Web Mode each web-capable persona owns its own session (`new_page`). For load/
concurrency smoke checks (performance persona), open multiple pages or repeat actions — but state
explicitly that **a few browser tabs is not server load testing**; distinguish UI-concurrency
smoke checks from real load testing in the finding.

## Output

Return **ONLY** your persona's canonical JSON object (see `finding-schema.md`). Set
`"mode": "web"` (or `"mixed"`). Runtime blockers go in `blockers`, never in `issues_found`.
