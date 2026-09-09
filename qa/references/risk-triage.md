# Risk Triage & Persona Routing (Director reference)

Purpose: decide **which personas to run** and **how deep**, instead of always firing all of them
at equal weight. Firing 20 personas at a one-line backend change invites invented findings from
the personas with nothing legitimate to do. This turns Phase 1's Risk Indicators into an actual
dispatch decision.

---

## Step 1 — Scope the change (diff-aware when possible)

If a diff/branch/commit is in scope, run `git diff` first and inventory:

- Files/modules touched, and their type (UI, API, schema/migration, config, infra, auth, docs).
- Shared utilities changed → find reverse dependencies (who imports them).
- Test files changed → **especially** deleted tests, `.skip`/`xit`, loosened asserts, blanket
  snapshot updates (regression tells).

If there is no diff (whole-feature or whole-codebase QA), scope by feature boundary instead.

---

## Step 2 — RCRCRC change-risk scan

Score each changed component on six axes (Karen Johnson's heuristic):

- **R**ecent — new features / new code areas are most vulnerable.
- **C**ore — essential functions that must keep working regardless of what changed.
- **R**isky — inherently dangerous areas (payments, auth, data migration, money math).
- **C**onfiguration-sensitive — behavior depends on environment/config.
- **R**epaired — recently bug-fixed areas (fixes introduce new bugs; mark historically weak spots).
- **C**hronic — areas that break perpetually.

The more axes a component hits, the more persona-sessions and depth it earns.

---

## Step 3 — Bach/Bolton risk guidewords (optional deeper scan)

For high-stakes changes, scan these; the more that apply to a component, the more it harbors
serious bugs. Gather evidence you can actually see (git churn, bug history, dependency fan-in/out).

- **Technology:** New Tech · New Code · Old Code · Changed Code · Brittle Code · Complexity ·
  Failure History · Upstream Dependencies · Downstream Dependencies · Distributed Components ·
  Open-Ended Input · Hard to Test.
- **Specification:** Ambiguity · Very High Precision · Mysterious Silence (spec omits error
  handling) · Undecided/Evolving Requirements · Copy-pasted Requirements.
- **Operational:** Critical Feature · Popular Feature · Strategic Feature · Misusable ·
  Insidious Failure (invisible symptoms).
- **Project:** Learning Curve · Rushed Work · Third-party Contributions · Not Yet Tested.

---

## Step 4 — Route personas by change type

Default library is large; **select** by what changed. Always-run in bold.

| Change signal | Run these personas |
|---|---|
| **Any change** | **requirement-compliance**, **regression-hunter** |
| UI / component / template | ux-frustration, accessibility, compatibility, i18n-localization, exploratory-user-behavior |
| API route / handler / contract | api-contract, security-abuse, input-validation-fuzzing, integration-impact |
| DB schema / migration / model | data-integrity, upgrade-migration, concurrency-race, integration-impact |
| Auth / session / permissions | security-abuse, privacy-data-protection, concurrency-race |
| Money / calculation / domain logic | domain-expert, data-integrity, input-validation-fuzzing |
| Async / jobs / webhooks / queues | concurrency-race, chaos, observability |
| Config / env / feature flags / infra | configuration-environment, upgrade-migration, observability |
| Logging / errors / monitoring | observability, error-path, chaos |
| Perf-sensitive / large data / lists | performance-scalability, data-integrity |
| Full pre-release / high-risk | **all applicable** at deep effort |

The user can override with `--personas a,b,c` (see the alias table in `qa.md`).

---

## Step 5 — Dynamic reassessment between waves

Risk is not static within a run. After each wave of findings:

- **Defects cluster.** A component that yielded one confirmed bug earns **more** sessions, not a
  checkmark. Every confirmed bug spawns a sibling hypothesis: "if validation failed here, check
  the same pattern in the other N endpoints" — the Product-consistency oracle applied
  offensively.
- **Risks evaporate.** Components that consistently pass drop in priority.
- **Re-seed the next wave** with what was confirmed AND what was killed and why, so later waves
  hunt differently instead of repeating dead ends.

Stop when a wave produces no new surviving (confirmed/plausible) findings — the run is "dry".
Bound re-hunt to 2 extra focused waves unless the user asked for exhaustive depth.
