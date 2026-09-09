# Severity, Likelihood, Confidence & Release Gate (shared)

Three **independent** axes. Do not collapse them. Most findings should land P2/P3 — P0 is rare
and must be earned with evidence.

---

## Severity (impact if it happens)

| Level | Name | Meaning |
|---|---|---|
| **P0** | Critical / Blocker | Data loss or corruption; security breach with a realistic exploit path; crash/freeze with no workaround; a core business transaction produces the wrong result (wrong pay, wrong charge). |
| **P1** | High | A business-critical function is broken or wrong, but a workaround exists or blast radius is bounded; broken primary workflow; incorrect calculation on a non-core path. |
| **P2** | Medium | Confusing behavior, missing edge-case handling, degraded-but-completable task, minor workflow friction. |
| **P3** | Low | Cosmetic, minor UX, optimization, nice-to-have. |

**Calibration rules:**

- "Security issue" is **not** automatically P0. It is P0 only when a realistic exploit path with
  material impact is evidenced (see `security-abuse` and `verification-protocol.md`). An
  informational security note with no reachable exploit is P2/P3.
- Severity is **exploitability/impact, not confidence.** A finding you're only 60% sure about
  can still be P0 in severity — it just carries `confidence: plausible`.
- Quality-of-life personas (ux-frustration, accessibility, charisma, i18n cosmetics) cap at
  **P1** unless the issue makes a task **impossible** for a class of users (e.g. keyboard-only
  users cannot complete checkout → that is P0/P1 territory).

---

## Likelihood (how often the trigger occurs)

`high` — happens on a common/default path, most users hit it.
`medium` — needs a specific but realistic input/state/role.
`low` — needs a rare combination, hostile intent, or an edge configuration.

Priority for fixing ≈ **severity × likelihood**. A P0/low and a P1/high may be scheduled
similarly; make both axes explicit so the human can decide.

---

## Confidence (how sure you are it is real)

| Value | Meaning |
|---|---|
| **confirmed** | Reproduced or directly observed with evidence (browser capture, API read-back, DB query, or an unambiguous code trace where the bug is plain on the cited lines). |
| **plausible** | Strong code-level inference, but not reproduced; a reasonable reviewer might find a mitigating factor. |
| **speculative** | A hypothesis with no located evidence. These do **not** belong in `issues_found` — put them in `detailed_findings` as "worth checking". |

Confidence is **clamped by verification** (see `verification-protocol.md`): a finding that a
2-of-3 verifier panel confirmed cannot claim `confirmed` on its own; only an unrefuted finding
with cited evidence earns `confirmed`.

---

## Cross-persona confidence boost

When **≥2 independent personas** report the same `component` + root cause, the Director raises
confidence one step and records `agreement_count`. Independent agreement is signal, not noise.
Conversely, a compound finding (e.g. `security-abuse` + `data-integrity` on the same field)
**escalates severity** one step — two lenses converging on one weak point is worse than either
alone.

---

## Release-confidence gate (Director computes this)

Compute the verdict deterministically from **confirmed** findings and coverage:

| Verdict | Criteria |
|---|---|
| **GO** | Zero confirmed P0; zero confirmed P1 on core flows; planned coverage executed; no critical coverage gap. |
| **GO-WITH-RISKS** | No confirmed P0; some confirmed P1/P2 that are **formally deferred** with named owners; or notable coverage gaps that the team accepts. Enumerate every residual risk + owner. |
| **NO-GO** | Any confirmed P0; or multiple confirmed P1 across core flows; or a coverage gap so large the risk is unknown. List the blocking items. |

Rules:

- Only **confirmed** findings drive NO-GO. `plausible`/`speculative` findings become a
  follow-up verification list, never a silent blocker.
- A tooling/environment **blocker** is not a defect — it degrades coverage and may force
  GO-WITH-RISKS ("could not test X"), but never counts as a P-anything.
- The gate is only as good as coverage: a "GO" on 20% coverage is really GO-WITH-RISKS. State
  the coverage basis explicitly.

---

## Severity vs Priority (for handoff to PM/PO)

Severity is a **QA/technical** judgment. **Priority** (business urgency) is owned by the
PO/stakeholder. Report severity; suggest priority; let the business set it. Classic pairs:
high-severity/low-priority = crash in a legacy feature nobody uses; low-severity/high-priority =
company name misspelled on the homepage.
