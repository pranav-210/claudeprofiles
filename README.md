# Claude Profiles — Role-Based Slash Commands

A set of expert role personas for use as custom slash commands in VS Code (Claude Code extension) or Claude Agent.

## Available Profiles

| Command | Role | Layer |
|---------|------|-------|
| `/pm` | Product Manager | Ideation & Product Definition |
| `/tpm` | Technical Product Manager | Ideation & Product Definition |
| `/ba` | Business Analyst | Ideation & Product Definition |
| `/architect` | Solution / System Architect | Architecture & Technical Design |
| `/techlead` | Engineering Lead / Tech Lead | Architecture & Technical Design |
| `/ux` | UX Designer | Experience & Interface Design |
| `/ui` | UI Designer / Design Engineer | Experience & Interface Design |
| `/engineer` | Senior Software Engineer | Core Engineering |
| `/specialized-engineer` | Specialized Engineer (Data/Security/Platform) | Core Engineering |
| `/qa` | QA Director — Multi-Persona QA Intelligence System | Quality & Testing |
| `/qa-classic` | QA Engineer / Tester (single persona, legacy) | Quality & Testing |
| `/sdet` | SDET | Quality & Testing |
| `/debugger` | Debugger | Core Engineering |

## Setup

Works with **Claude Code** (slash commands) and **Cursor** (agent skills). Canonical prompt bodies live at the repo root (`*.md`). **Install transforms them per host** — no hand-maintained Cursor copies in git.

### Install (recommended)

From the `claudeprofiles` directory:

```powershell
# Windows
.\install.ps1 -Scope Global     # ~/.claude + ~/.cursor
.\install.ps1 -Scope Project    # .claude + .cursor in this repo
.\install.ps1                   # both
```

```bash
# macOS/Linux
chmod +x install.sh
./install.sh global
./install.sh project
./install.sh                    # both
```

**What install does:**

1. `scripts/deploy_profiles.py` — reads `profiles/manifest.json` + `packaging/hosts.json`, deploys to each agent
2. `scripts/merge_mcp.py` — merges MCP servers from `mcp/manifest.json` (skip with `-SkipMcp`)

```text
profiles/manifest.json + *.md  ──►  deploy_profiles.py  ──►  ~/.claude/skills/
packaging/hosts.json                                    ──►  ~/.cursor/skills/
mcp/manifest.json          ──►  merge_mcp.py         ──►  ~/.cursor/mcp.json, etc.
```

Restart Claude Code / Cursor chat sessions after install.

**Options:**

```powershell
.\install.ps1 -Scope Global -SkipMcp      # profiles only
.\install.ps1 -Scope Global -ForceMcp     # refresh claudeprofiles MCP entries
```

### Manual install (advanced)

If you cannot run Python, copy root `*.md` into `~/.claude/skills/<name>/SKILL.md` (with YAML frontmatter `name` + `description`) and `cp -r qa/personas ~/.claude/skills/qa/personas`.

## Usage

```
/pm Define a feature for onboarding new users with social login

/architect Design the backend service for a real-time notification system

/qa Test this new employee import feature

/qa --deep Test the payment reconciliation module end-to-end

/qa --parallel Quick sweep of the login flow changes

/qa-classic Write test cases for the checkout flow including payment failure scenarios

/engineer Review the following authentication middleware for security and correctness
```

You can also invoke them with selected code in your editor — files that include `$SELECTION` will automatically include your highlighted code.

## Dynamic Placeholders

- `$ARGUMENTS` — text you type after the command name
- `$SELECTION` — code or text selected in your editor at time of invocation

## File Structure

```
claudeprofiles/
├── README.md
├── install.ps1 / install.sh
├── pm.md, tpm.md, …       # Canonical prompt bodies (agent-agnostic)
├── qa.md, qa-classic.md
├── profiles/
│   └── manifest.json      # Deploy metadata (skill names, descriptions, assets)
├── packaging/
│   └── hosts.json         # Per-agent install paths + adapters
├── qa/personas/           # QA persona prompts (bundled asset)
├── mcp/
│   ├── manifest.json
│   └── hosts.json
└── scripts/
    ├── deploy_profiles.py # Profile → Claude commands / Cursor skills
    └── merge_mcp.py
```

## Multi-Persona QA (`/qa`)

The enhanced `/qa` command runs a **QA Director** that simulates a full QA team using 12 specialized personas:

```
QA Director
    ├── Requirement Compliance QA
    ├── Exploratory User Behavior QA
    ├── Integration Impact QA
    ├── Regression Hunter QA
    ├── Security Abuse QA
    ├── Performance & Scalability QA
    ├── Data Integrity QA
    ├── UX Frustration QA
    ├── Accessibility QA
    ├── Compatibility QA
    ├── Chaos QA
    └── Domain Expert QA
```

### Execution modes

| Mode | Invocation | Behavior |
|------|------------|----------|
| **Parallel** (default) | `/qa …` or `/qa --parallel …` | Dispatches 12 sub-agents in parallel — fast, independent lenses; context is split per agent |
| **Deep** | `/qa --deep …`, `/qa --sequential …`, or `/qa --comprehensive …` | Runs each persona one-by-one in main context on the same application unit — slower, more accurate, full context per persona |
| **Web** | `/qa --web …` (combines with parallel or deep) | Web-capable personas drive a real browser via **Chrome DevTools MCP** — live UI interaction, console/network evidence, multi-browser load runs |

Each persona returns structured JSON findings. The Director consolidates them into a single **QA Execution Report** with prioritized defects, test cases, regression recommendations, and release confidence.

Use `/qa --deep` when accuracy matters more than speed (complex features, large codebases, pre-release validation). Use `/qa --parallel` for quick multi-perspective sweeps. Use `/qa --web` when the app is running and UI personas must perform **manual-style browser testing** (exploratory, UX, accessibility, compatibility, chaos, performance/load, regression).

Use `/qa-classic` when you want the original single QA Engineer persona without team orchestration.

### Web QA and MCP auto-setup

`/qa --web` enables **Chrome DevTools MCP** for web-capable personas (exploratory, UX, accessibility, compatibility, chaos, performance, regression). Each parallel sub-agent can open its own browser session for concurrent UI and load-style testing. MCP config is merged automatically — do not hand-edit unless customizing.

**Web-capable personas** use live browser tools when `--web` is set; all other personas remain code/static analysis.

**Examples:**

```text
/qa --web https://localhost:3000/dashboard
/qa --deep --web Test checkout flow at https://staging.example.com
/qa --web --personas ux,accessibility,performance https://app.example.com
```

**One manifest, many hosts:** `mcp/manifest.json` defines required MCP servers once. `mcp/hosts.json` maps each IDE (Cursor, Claude Code, VS Code, …) to its config file path. `scripts/merge_mcp.py` merges entries **idempotently** — existing user-defined servers are preserved; only missing `claudeprofiles`-managed servers are added.

```text
mcp/manifest.json  ──►  scripts/merge_mcp.py  ──►  ~/.cursor/mcp.json
                                              ──►  ~/.claude/settings.json (mcpServers)
                                              ──►  .cursor/mcp.json (project scope)
```

**Install (profiles + MCP in one step):**

```powershell
.\install.ps1 -Scope Global          # skills/commands + MCP for Cursor + Claude Code
.\install.ps1 -Scope Global -ForceMcp   # update claudeprofiles-managed MCP entries
.\install.ps1 -Scope Global -SkipMcp     # profiles only, no MCP changes
```

```bash
./install.sh global
./install.sh global --force-mcp
./install.sh global --skip-mcp
```

**Adding a new agent:** add one entry to `packaging/hosts.json` (profiles) or `mcp/hosts.json` (MCP) — no duplicate prompt files.

**Prerequisites:** Node.js 18+ (for `npx chrome-devtools-mcp`). Restart IDE chat sessions after install.
