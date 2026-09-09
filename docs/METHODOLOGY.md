# The Software Delivery Methodology

A complete, chained methodology for taking **any** software application from raw idea to verified
release, using a suite of role profiles and a multi-persona QA system that run as slash-command
skills in Claude Code and Cursor.

The core idea: each role **consumes** a known upstream artifact and **produces** a known
downstream one, every artifact carries **traceable IDs** and a **handoff verdict**, and an
orchestrator (`/sdlc`) chains them while enforcing gates. The result is not 20 disconnected chat
personas — it is one pipeline where quality is built in at every stage and verified adversarially
at the end.

---

## The pipeline at a glance

```mermaid
flowchart TB
  brief[00 Brief / idea] --> pm["/pm → 01 PRD"]
  pm --> tpm["/tpm → 02 Tech assessment (NFRs, RAID)"]
  tpm --> ba["/ba → 03 Requirements (FR/NFR/BR ids)"]
  ba --> arch["/architect → 04 Architecture + ADRs"]
  arch --> sec["/security-engineer → 04b Threat model (SEC ids)"]
  arch --> tl["/techlead → 05 Implementation plan (T ids)"]
  ba --> ux["/ux → 06 UX spec"]
  ux --> ui["/ui → 07 UI spec"]
  arch --> data["/data-engineer → 08 Data spec"]
  arch --> devops["/devops → 08b DevOps plan"]
  tl --> eng["/engineer, /specialized-engineer → 09 Implementation"]
  ui --> eng
  data --> eng
  eng --> qa["/qa → 10 QA report (TC/DEF ids)"]
  qa --> sre["/sre → 10b Production-readiness review"]
  qa --> debug["/debugger → fixes + regression tests"]
  eng --> docs["/tech-writer → 11 Docs + release notes"]
  qa --> rel["/release-manager → 12 Go/No-Go + release"]
  sre --> rel
  sec --> rel
  devops --> rel
  docs --> rel
  rel -->|post-release metrics| pm
```

`/sdlc` is the conductor that walks this graph, creating the artifacts and enforcing the
`HANDOFF: READY` gate between stages.

---

## The roles

### Product & definition
- **`/pm`** — Product Manager. Reframes the problem, writes the PRD with `US-###` stories,
  success metrics, non-goals, and a rollout plan.
- **`/tpm`** — Technical Product Manager. Bridges PRD → architecture: quantifies NFRs (real
  numbers), builds a RAID log, and sets milestone cut lines. Reads the actual repo.
- **`/ba`** — Business Analyst. Owns the **ID scheme** (`FR/NFR/BR-###`) and the **traceability
  matrix**; writes flows, business rules, acceptance criteria, and the data dictionary.

### Architecture & design
- **`/architect`** — Solution/System Architect. C4 diagrams, capacity arithmetic, trust
  boundaries, technology-selection matrix, and **one ADR per significant decision**.
- **`/security-engineer`** — Threat modeler. STRIDE model on the architecture, injects `SEC-###`
  security requirements, and reviews before release.
- **`/ux`** — UX Designer. Journeys, screen inventory (with all states), task flows, microcopy.
- **`/ui`** — UI Designer / Design Engineer. Token delta, component specs with props, state
  matrices, computed contrast ratios.

### Build
- **`/techlead`** — Engineering Lead. Vertical-slice task breakdown (`T-###`), interface stubs,
  release-readiness and PR-review checklists.
- **`/engineer`** — Senior Engineer. Implements a task with tests actually run, emits a change
  summary. Defers root-cause work to `/debugger`, test architecture to `/sdet`.
- **`/specialized-engineer`** — Generalist router for Data/Security/Platform work; prefers the
  dedicated profiles for depth.
- **`/data-engineer`** — Data Engineer / DBA. Schema, reversible migrations, indexing, pipelines,
  retention/PII.
- **`/devops`** — DevOps / Platform Engineer. CI/CD, IaC, environment parity, secrets,
  deploy/rollback.
- **`/debugger`** — Systematic root-cause analysis with a reproduction gate, hypothesis log,
  3-strikes rule, and a regression test with every fix.

### Quality & release
- **`/qa`** — QA Director (21 personas, adversarial verification). See below.
- **`/qa-classic`** — single-persona tester for quick, lightweight test-case work.
- **`/sdet`** — Test automation that extends the existing stack, mapped to risk, actually run.
- **`/sre`** — Site Reliability Engineer. SLIs/SLOs, alerts, runbooks, production-readiness review.
- **`/tech-writer`** — User & developer docs, API reference, release notes, docs-vs-code sync.
- **`/release-manager`** — Aggregates every gate verdict into a Go/No-Go, plans the release, owns
  rollback criteria and post-release verification.

---

## Conventions that make it chain

### Artifacts
All work for one feature lives under `docs/sdlc/<feature-slug>/` as numbered stage files
(`01-prd.md`, `02-tech-assessment.md`, …). Each carries YAML frontmatter:

```yaml
---
stage: 4
status: draft        # draft | ready | blocked
upstream: [03-requirements.md, 02-tech-assessment.md]
version: 0.1
date: 2026-08-23
---
```

Architecture decisions additionally go to `docs/adr/ADR-###.md` (org knowledge authority #2).

### Traceable IDs
`US-###` (stories) → `FR/NFR/BR-###` (requirements) → `SEC-###` (security) → `ADR-###`
(decisions) → `T-###` (tasks) → `TC-###` (test cases) → `DEF-###` (defects). Every artifact has a
**Traceability** section citing the upstream IDs it satisfies. This is what lets QA's
`requirement-compliance` persona verify coverage against real IDs instead of vibes.

### Handoff gates
Every artifact ends with **`HANDOFF: READY for <next role>`** or **`HANDOFF: BLOCKED on <ids>`**.
`/sdlc` will not advance past a BLOCKED upstream — blockers surface to you instead of silently
propagating.

### Clarify discipline (all roles)
If required inputs are missing, a role asks **at most 5 blocking questions**, then records every
other unknown in an **Assumptions table** (`assumption | risk if wrong | how to validate`). No
role silently guesses.

---

## The QA system (`/qa`)

A QA Director orchestrates **21 specialized personas**, each owning a distinct bug population, then
**adversarially verifies** their findings before anything is called a defect.

- **Risk-based selection** — the Director triages the change (RCRCRC + risk guidewords) and runs
  only the relevant personas, not all 21, so personas with nothing legitimate to test don't invent
  findings.
- **One canonical finding schema** — every persona returns the same envelope with `location`,
  `evidence_excerpt`, `oracle_violated`, and independent `severity` / `likelihood` / `confidence`
  axes.
- **Adversarial verification (Phase 4.5)** — every P0/P1 faces a 3-voter refutation panel under a
  kill mandate; only **CONFIRMED** findings drive the release verdict. This is the primary
  false-positive killer.
- **Coverage matrix + honest verdict** — the report says what was tested, what passed, what was
  *not* examined, and computes **GO / GO-WITH-RISKS / NO-GO** deterministically from confirmed
  findings and coverage.

Personas (owned bug population): requirement-compliance, exploratory-user-behavior,
integration-impact, regression-hunter, security-abuse, performance-scalability, data-integrity,
ux-frustration, accessibility, compatibility, chaos, domain-expert, **concurrency-race**,
**api-contract**, **privacy-data-protection**, **i18n-localization**, **upgrade-migration**,
**observability**, **input-validation-fuzzing**, **configuration-environment**, **error-path**.

Modes: `/qa` (parallel, default) · `/qa --deep` (sequential, comprehensive) · `/qa --web` (live
browser via Chrome DevTools MCP) · `/qa --exhaustive` (adds a bounded re-hunt loop + cross-model
verifier) · `/qa --personas a,b,c`. Shared references live in `qa/references/` (finding schema,
heuristics, severity rubric, false-positive taxonomy, risk triage, verification protocol,
web-mode).

---

## Running it

### Orchestrated (recommended for a whole feature)
```
/sdlc Build a payroll correction workflow with approvals
/sdlc --from 04 --to 07 <feature-slug>     # run a slice
/sdlc --resume <feature-slug>              # continue from pipeline state
```
`/sdlc` creates `docs/sdlc/<feature-slug>/`, runs each role in order, enforces handoff gates, and
maintains a `_pipeline.md` state file.

### Stage by stage (full control)
Run each role yourself, feeding its output to the next:
```
/pm  Define onboarding with social login
/ba  # consumes 01-prd.md
/architect  # consumes 03-requirements.md → 04-architecture.md + ADRs
…
/qa --deep  # consumes the implementation → 10-qa-report.md
/release-manager  # aggregates all gate verdicts → Go/No-Go
```

### Slices for smaller work
Not every change needs the whole pipeline. A bug fix might be just `/debugger` → `/qa`. A UI tweak
might be `/ux` → `/ui` → `/engineer` → `/qa --personas ux,accessibility,compatibility`. Scale the
process to the change; the roles and gates are there when you need them.

---

## Design principles baked into every profile

- **Agentic, not conversational** — roles read the repo and upstream artifacts and verify claims
  against source (source > ADR > SystemModels > graphify > memsearch).
- **Evidence over opinion** — findings cite `file:line` and name the oracle they violate.
- **Verify before "done"** — "I ran X and saw Y", never "it compiles".
- **Surgical & simple** — minimum change that solves the problem; no speculative abstraction.
- **Honest coverage** — what was *not* done is disclosed, not hidden.
