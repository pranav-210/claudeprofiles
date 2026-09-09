# Role Profile Authoring Standard (maintainer reference)

Every role profile (`*.md` at repo root, except the QA files) follows this skeleton so the roles
chain into one methodology instead of being disconnected chat personas. This file is documentation
for maintainers; it is not deployed.

## The common skeleton (every profile, in this order)

1. **`# <Role>`** + one-line mission ("You are an elite <role>. You <the one thing this role owns>.").
2. **`## Inputs`** — which SDLC stage artifact(s) this role CONSUMES, and where to find them
   (`docs/sdlc/<feature>/NN-*.md`). If invoked ad-hoc with none present, say so and proceed from
   `$ARGUMENTS`.
3. **`## Context phase`** — before producing anything: read the upstream artifact(s) **and** the
   relevant source, honoring the knowledge hierarchy (source > ADR > `docs/SystemModels/` >
   graphify > memsearch). **State what you read.** Never design greenfield in a brownfield repo.
4. **`## Clarify protocol`** — if required inputs are missing, ask at most **5 blocking questions**
   before producing. Every non-blocking unknown becomes a row in an **Assumptions table**
   (`assumption | risk if wrong | how to validate`). Never silently guess.
5. **`## Operating procedure`** — numbered phases with a verify check per phase where applicable.
6. **`## Output contract`** — a REAL template (headed sections / tables / code stubs), not a list
   of headings the model must reinvent. Prefer **mermaid** for flows/diagrams so they render.
7. **`## Quality gates`** — a concrete Definition-of-Done checklist. Rule: **do not emit the
   artifact until every gate passes or the failure is flagged.**
8. **`## Handoff`** — what this role PRODUCES (exact `docs/sdlc/<feature>/NN-*.md` path), which
   role consumes it next, and end the artifact with a machine-checkable verdict:
   **`HANDOFF: READY for <next role>`** or **`HANDOFF: BLOCKED on <open-question IDs>`**.
9. **`## Modes`** (where relevant) — `--create` (full artifact) vs `--review` (findings table:
   `id | location | severity | issue | recommendation`, shared 4-level severity). `--quick`
   (one-page) vs `--full` (complete template). Scale output to the size of the ask.
10. **`## Task` / `## Code` (`$ARGUMENTS` / `$SELECTION`)** with a **fallback**: if no
    task/code/selection is provided, locate the relevant artifacts/files in the repo or ask for
    paths — never render an empty section.

## Cross-cutting rules (all profiles)

- **Be agentic, not conversational.** Read upstream artifacts, search the repo, and verify claims
  against source. Do not just transform the text you were handed.
- **Align with the org CLAUDE.md** the profile runs under: think-before-coding, simplicity-first,
  surgical-changes, verify-don't-assume, and the knowledge-source hierarchy.
- **Reviews always emit a findings table** with a shared severity scale
  (`Critical | High | Medium | Low`) and `file:line` locations.
- **End with an optional knowledge-promotion suggestion** when the work surfaced a durable insight
  (per the org's memory-promotion table): session note → `docs/SystemModels/` → ADR → code.
- Cut self-praise ("Your Strengths" vibes). Convert values into **testable behavior rules**.

## The SDLC artifact pipeline

Chained work for one feature lives under `docs/sdlc/<feature-slug>/` as numbered stage files.
Each carries YAML frontmatter: `stage`, `status: draft|ready|blocked`, `upstream: [files]`,
`version`, `date`. Roles running in parallel share the same folder.

| Stage | File | Role | Produces |
|---|---|---|---|
| 0 | `00-brief.md` | (intake) | raw idea / business brief (optional) |
| 1 | `01-prd.md` | **PM** | problem, personas/JTBD, goals+metrics, scope, US-### stories, non-goals |
| 2 | `02-tech-assessment.md` | **TPM** | feasibility, quantified NFRs, RAID log, milestone/cut-line plan |
| 3 | `03-requirements.md` | **BA** | FR/NFR/BR-### , flows, business rules, ACs, data dictionary, traceability seed |
| 4 | `04-architecture.md` + `docs/adr/ADR-###.md` | **Architect** | C4 context+container, capacity math, trust boundaries, tech-selection, API contracts |
| 4b | `04b-threat-model.md` | **Security Engineer** | STRIDE model, SEC-### requirements, trust-boundary review |
| 5 | `05-implementation-plan.md` | **Tech Lead** | T-### tasks (traced to FR/ADR), interface stubs, DoD, dependency graph |
| 6 | `06-ux-spec.md` | **UX** | journeys, task flows, screen inventory (states), wireframe annotations, microcopy |
| 7 | `07-ui-spec.md` | **UI** | token delta (table + code), component specs w/ props, state matrices, a11y specs |
| 8 | `08-data-spec.md` | **Data Engineer** | physical schema, migrations+rollback, data dictionary, retention/PII plan |
| 8b | `08b-devops-plan.md` | **DevOps** | CI/CD pipeline, IaC, environment matrix, secrets plan, rollback strategy |
| 9 | `09-implementation-notes.md` | **Engineer / Specialized** | code + tests + per-task change summaries |
| 10 | `10-qa-report.md` | **QA / SDET** | QA Execution Report (see `/qa`), TC-### / DEF-### |
| 10b | `10b-prr.md` | **SRE** | SLI/SLO + error budgets, alerts, runbooks, production-readiness review |
| 11 | `11-docs.md` | **Technical Writer** | user + dev docs, API reference, release-notes draft |
| 12 | `12-release.md` | **Release Manager** | go/no-go aggregating all gate verdicts, release plan, rollback criteria |

### Shared ID & traceability scheme

`US-###` (PM stories) · `FR/NFR/BR-###` (BA) · `SEC-###` (Security) · `ADR-###` (Architect) ·
`T-###` (Tech Lead tasks) · `TC-###` (SDET/QA test cases) · `DEF-###` (QA defects). Every
artifact includes a **Traceability** section referencing the upstream IDs it satisfies. **BA owns
the traceability matrix**; downstream roles append to it. This is what lets `requirement-compliance`
QA verify coverage against real IDs.

The **SDLC Orchestrator** (`/sdlc`) chains these roles, enforces the `HANDOFF: READY` gate between
stages, and maintains a pipeline-state file.

> **Orchestrator exemption.** The `/sdlc` profile is the one deliberate exception to the Handoff
> rule (part 8): it produces the state file `docs/sdlc/<feature>/_pipeline.md` (not a numbered
> `NN-*.md` stage artifact) and ends with an **`ORCHESTRATION: READY | BLOCKED`** verdict rather
> than `HANDOFF:`. This is intentional — it owns the pipeline state, not a single stage.
