# Web Mode — Chrome DevTools MCP (shared instructions)

When the Director passes this block, you are in **Web Mode** (`--web`). You MUST perform **live browser testing** — do not rely on static code review alone for UI/runtime findings.

## Prerequisites

- MCP server: `chrome-devtools` (installed by `install.ps1` / `install.sh` into IDE config)
- Node.js 18+ on PATH
- Target URL and auth notes from the Director's Web Context block

If MCP tools are unavailable, return JSON with a single P1 issue describing the blocker and list static analysis only under `detailed_findings`.

## Before any browser action

1. **Read MCP tool schemas** before calling (`CallMcpTool` in Cursor; host-native MCP in Claude Code). Server name: `chrome-devtools` (or `user-chrome-devtools` if that is how the host exposes it).
2. Confirm the app responds at the target URL (`navigate_page`). If unreachable, report blocker — do not invent UI state.
3. Record every action you take for reproducible steps in your JSON output.

## Core browser workflow

| Goal | Typical tools |
|------|----------------|
| Open app | `navigate_page`, `new_page` |
| Interact | `click`, `fill`, `fill_form`, `type_text`, `press_key`, `hover`, `drag`, `upload_file` |
| Observe UI | `take_snapshot`, `take_screenshot` |
| Console errors | `list_console_messages`, `get_console_message` |
| Network / API | `list_network_requests`, `get_network_request` |
| Performance / load | `performance_start_trace`, `performance_stop_trace`, `performance_analyze_insight`, `lighthouse_audit` |
| Viewport / device | `resize_page`, `emulate` |
| Script probes | `evaluate_script` |
| Wait for async UI | `wait_for` |

## Evidence rules

- Base **issues_found** on runtime evidence: console error text, failed HTTP status, visible broken state, trace metrics — not guesses from source code.
- Include URL, action sequence, and captured evidence reference in each finding.
- Use `take_screenshot` or `take_snapshot` when reporting visual or UX defects.
- After destructive or chaos scenarios, verify recovery with a fresh navigation or page state check.

## Parallel sub-agents and multiple browsers

In **parallel Web Mode**, each web-capable sub-agent owns its own browser session. Use `new_page` to isolate your session — do not assume shared state with other personas.

For **load / concurrency** scenarios (Performance persona): open multiple pages or repeat navigations/actions to simulate concurrent UI load; capture traces and network timing per session.

## Output

Still return **ONLY** the JSON object defined in your persona file. Add a top-level `"web_mode": true` field and `"browser_evidence": ["string"]` listing URLs visited and key captures when Web Mode was active.
