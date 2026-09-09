# Claude Profiles — an SDLC Role Suite + Multi-Persona QA

A suite of expert **role profiles** and a **multi-persona QA system**, deployed as slash-command
skills for **Claude Code** and **Cursor**. Together they form one chained methodology for taking a
software application from idea to verified release.

> **The full playbook:** [`docs/METHODOLOGY.md`](docs/METHODOLOGY.md) — how the roles chain, the
> artifact/ID conventions, and how to run it end-to-end.

## Profiles

| Command | Role | Stage |
|---------|------|-------|
| `/sdlc` | **SDLC Orchestrator** — chains every role end-to-end, enforcing handoff gates | Conductor |
| `/pm` | Product Manager | Definition |
| `/tpm` | Technical Product Manager | Definition |
| `/ba` | Business Analyst | Definition |
| `/architect` | Solution / System Architect | Architecture |
| `/security-engineer` | Security Engineer / threat modeler | Architecture |
| `/ux` | UX Designer | Design |
| `/ui` | UI Designer / Design Engineer | Design |
| `/techlead` | Engineering Lead / Tech Lead | Build |
| `/engineer` | Senior Software Engineer | Build |
| `/specialized-engineer` | Specialized Engineer (Data/Security/Platform router) | Build |
| `/data-engineer` | Data Engineer / DBA | Build |
| `/devops` | DevOps / Platform Engineer | Build |
| `/debugger` | Debugger (root-cause + regression test) | Build |
| `/qa` | **QA Director** — 21 personas + adversarial verification | Quality |
| `/qa-classic` | Single-persona QA Engineer (lightweight) | Quality |
| `/sdet` | SDET — test automation | Quality |
| `/sre` | Site Reliability Engineer | Quality |
| `/tech-writer` | Technical Writer | Release |
| `/release-manager` | Release Manager — go/no-go + rollout | Release |

## Setup

Works with **Claude Code** and **Cursor**. Canonical prompt bodies live at the repo root (`*.md`);
**install transforms them per host** into `SKILL.md` skills — no hand-maintained copies in git.

### Install

```powershell
# Windows (PowerShell)
.\install.ps1 -Scope Global     # ~/.claude/skills + ~/.cursor/skills + MCP
.\install.ps1 -Scope Project    # .claude/skills + .cursor/skills in this repo
.\install.ps1                   # both scopes
```

```bash
# macOS / Linux (or Git Bash on Windows)
chmod +x install.sh
./install.sh global
./install.sh project
./install.sh                    # both
```

**What install does:**

1. `scripts/deploy_profiles.py` — reads `profiles/manifest.json` + `packaging/hosts.json`, renders
   each profile to a per-host `SKILL.md`, and copies the QA assets (`qa/personas`, `qa/references`).
2. `scripts/merge_mcp.py` — merges MCP servers from `mcp/manifest.json` into each host's config
   (skip with `-SkipMcp` / `--skip-mcp`).

```text
profiles/manifest.json + *.md  ──►  deploy_profiles.py  ──►  ~/.claude/skills/<name>/SKILL.md
packaging/hosts.json           + qa/personas + qa/references   ~/.cursor/skills/<name>/SKILL.md
mcp/manifest.json + mcp/hosts.json ──► merge_mcp.py  ──►  ~/.claude.json, .mcp.json, ~/.cursor/mcp.json
```

Restart Claude Code / Cursor chat sessions after install.

**Options:**

| PowerShell | Bash | Effect |
|---|---|---|
| `-SkipMcp` | `--skip-mcp` | Deploy profiles only, no MCP changes |
| `-ForceMcp` | `--force-mcp` | Refresh claudeprofiles-managed MCP entries (never touches your own) |
| `-DryRun` | `--dry-run` | Print every action without writing a single file |
| `-Validate` | `--validate` | Check manifest ↔ files ↔ hosts consistency and exit (CI-friendly) |

### Validate before installing

```bash
python scripts/deploy_profiles.py --validate     # or: ./install.sh --validate
```
This verifies every manifest profile has its source `.md`, every asset directory exists, every host
id is registered, descriptions are single-line, skill names are directory-safe, and no root `*.md`
is an orphan (present but not in the manifest). CI can gate on it.

### Manual install (no Python)

Copy each root `*.md` into `~/.claude/skills/<name>/SKILL.md` with YAML frontmatter (`name`,
`description`, and `disable-model-invocation: true` for `qa`, `qa-classic`, and `sdlc`), then copy
the QA assets:

```bash
cp -r qa/personas   ~/.claude/skills/qa/personas
cp -r qa/references ~/.claude/skills/qa/references
```

## Usage

```text
/sdlc Build a payroll correction workflow with approvals   # orchestrate the whole feature
/pm   Define onboarding with social login
/architect Design the backend for real-time notifications
/qa        Test this employee-import feature                # parallel multi-persona QA
/qa --deep Test the payment reconciliation module end-to-end
/qa --web  https://localhost:3000/checkout                  # live browser testing
/debugger  Users intermittently see a blank dashboard after login
```

- **`$ARGUMENTS`** — text typed after the command. Every profile has a fallback when it's empty
  (it locates the relevant artifacts or asks).
- **`$SELECTION`** — code/text selected in the editor (Cursor). Profiles that touch code include it;
  in the Claude Code CLI (no editor selection), the profile locates the relevant files instead.

## The QA system (`/qa`)

A **QA Director** orchestrates 21 specialized personas — each owning a distinct bug population —
then **adversarially verifies** their findings before calling anything a defect.

```
QA Director
 ├─ requirement-compliance   ├─ security-abuse         ├─ concurrency-race        ├─ observability
 ├─ exploratory-user-behavior├─ performance-scalability├─ api-contract            ├─ input-validation-fuzzing
 ├─ integration-impact       ├─ data-integrity         ├─ privacy-data-protection ├─ configuration-environment
 ├─ regression-hunter        ├─ ux-frustration         ├─ i18n-localization       └─ error-path
 ├─ accessibility            ├─ compatibility          ├─ upgrade-migration
 └─ chaos                    └─ domain-expert
```

**What makes it find more real bugs with fewer false positives:**

- **Risk-based selection** — the Director triages the change and runs only the relevant personas.
- **One canonical finding schema** — `location`, `evidence_excerpt`, `oracle_violated`, and
  independent `severity` / `likelihood` / `confidence` axes (`qa/references/finding-schema.md`).
- **Adversarial verification** — every P0/P1 faces a 3-voter refutation panel under a kill mandate;
  only **CONFIRMED** findings drive the verdict (`qa/references/verification-protocol.md`).
- **Deep heuristic catalogs** — SFDIPOT coverage, attack data, consistency oracles, tours per
  persona (`qa/references/heuristics.md`).
- **Honest coverage** — a report says what was tested, what passed, and what was *not* examined,
  then computes **GO / GO-WITH-RISKS / NO-GO**.

| Mode | Invocation | Behavior |
|------|------------|----------|
| **Parallel** (default) | `/qa …` | Dispatches personas as parallel sub-agents — fast, isolated lenses |
| **Deep** | `/qa --deep …` | Director adopts each persona sequentially — slower, full context |
| **Web** | `/qa --web …` | Web-capable personas drive a real browser via Chrome DevTools MCP |
| **Exhaustive** | `/qa --exhaustive …` | Adds a bounded re-hunt loop + cross-model verifier |
| **Selective** | `/qa --personas security,data …` | Runs only the named personas |

### Web QA and MCP

`/qa --web` uses **Chrome DevTools MCP** for web-capable personas. `mcp/manifest.json` defines the
server once; `mcp/hosts.json` maps each host to its config file, and `merge_mcp.py` merges entries
**idempotently** — your own MCP servers are never overwritten (even with `--force`, which only
refreshes claudeprofiles-managed entries). Prerequisite: Node.js 18+.

MCP targets by host (corrected to where each tool actually reads MCP config):

```text
Claude Code (user)     ~/.claude.json         (top-level mcpServers)
Claude Code (project)  .mcp.json              (top-level mcpServers)
Cursor (global)        ~/.cursor/mcp.json
Cursor (project)       .cursor/mcp.json
```

## File structure

```
claudeprofiles/
├── README.md
├── install.ps1 / install.sh
├── pm.md, tpm.md, ba.md, …            # 20 canonical profile bodies (agent-agnostic)
├── qa.md, qa-classic.md, sdet.md
├── docs/
│   ├── METHODOLOGY.md                 # the end-to-end playbook
│   └── profile-authoring.md           # the common role skeleton + SDLC pipeline spec
├── qa/
│   ├── personas/                      # 21 QA persona prompts (bundled asset)
│   └── references/                    # shared QA references (schema, heuristics, rubric, …)
├── profiles/manifest.json             # deploy metadata (skill names, descriptions, assets)
├── packaging/hosts.json               # per-host install paths + adapters
├── mcp/{manifest.json,hosts.json}     # MCP servers + per-host config paths
└── scripts/
    ├── deploy_profiles.py             # profile → SKILL.md; --validate / --dry-run
    └── merge_mcp.py                   # idempotent MCP merge; --dry-run
```

## Extending the suite

- **New role profile** — add a root `<name>.md` (follow `docs/profile-authoring.md`) **and** a
  `profiles/manifest.json` entry (`source`, `skill.name`, `skill.description`, `hosts`). Run
  `--validate` to confirm it's wired; an orphan `*.md` fails validation.
- **New QA persona** — add `qa/personas/<name>.md` (follow `qa/references/persona-authoring.md`).
  It auto-deploys (the whole `qa/personas` tree is copied). Also add it to the registry table in
  `qa.md` and to the QA persona list here so the Director dispatches it.
- **New host** — add one entry to `packaging/hosts.json` (profiles) or `mcp/hosts.json` (MCP).
