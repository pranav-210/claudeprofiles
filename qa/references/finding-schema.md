# QA Canonical Schema (shared by every persona)

Every persona returns **ONE JSON object** that conforms to this envelope. Persona-specific
detail goes under `details`. Do not invent top-level fields. Do not omit required fields —
if a value is unknown, use `null` and say why in `notes`, never drop the key.

The Director's parse/dedup/verify/report phases depend on this shape being identical across
all personas. A finding with no `location` is not verifiable and will be auto-demoted to
`confidence: "speculative"`.

## Envelope

```json
{
  "persona": "security-abuse",
  "mode": "static | web | mixed",
  "coverage": {
    "examined": ["what you actually looked at — files, flows, endpoints, viewports, requirements IDs"],
    "not_examined": ["what you did NOT look at"],
    "not_examined_reason": "why (no browser in static mode, no DB access, out of scope, time/'budget)",
    "sfdipot_swept": ["Structure","Function","Data","Interfaces","Platform","Operations","Time"],
    "passed_checks": ["scenarios you exercised that behaved correctly — this is real signal, not filler"]
  },
  "tests_created": [
    {
      "id": "SEC-T-001",
      "title": "string",
      "type": "positive | negative | boundary | state-transition | combinatorial | scenario | destructive",
      "steps": ["string"],
      "test_data": ["exact values used — '', 2147483648, '𝔘𝔫𝔦𝔠𝔬𝔡𝔢', etc."],
      "expected_result": "string",
      "priority": "P0 | P1 | P2 | P3"
    }
  ],
  "issues_found": [
    {
      "id": "SEC-I-001",
      "title": "short headline, <= 120 chars",
      "location": {
        "file": "src/api/orders.ts",
        "line": 142,
        "symbol": "createOrder",
        "url": null,
        "action_trace": null
      },
      "evidence_excerpt": "the actual offending line(s) of code, or console/network capture — quoted, not paraphrased",
      "oracle_violated": "Product | History | Claims | Users | World | Explainability | Familiar | Image | Comparable | Purpose | Statutes-Standards",
      "why_a_bug": "the mechanism — WHY this is wrong, not a restatement of the symptom",
      "failure_scenario": "concrete inputs/state -> wrong output/crash. Not 'could fail' — what fails, with what input, producing what",
      "repro_steps": ["string"],
      "impact": "user/business consequence — who is hurt and how",
      "severity": "P0 | P1 | P2 | P3",
      "likelihood": "high | medium | low",
      "confidence": "confirmed | plausible | speculative",
      "verification_method": "observed-in-browser | api-read-back | db-query | code-trace | static-inference",
      "recommendation": "the fix in outcome terms, at the root cause",
      "component": "stable dedup key — normalized area, e.g. 'orders-api:createOrder' or 'checkout:payment-form'",
      "details": {}
    }
  ],
  "blockers": [
    {
      "id": "SEC-B-001",
      "title": "what stopped you (missing MCP, no test env, auth failed, no DB access)",
      "impact_on_coverage": "what you could not test because of it",
      "needed_to_resolve": "what would unblock you"
    }
  ],
  "detailed_findings": ["narrative notes that don't fit a structured issue"],
  "notes": "assumptions, null-value explanations, self-critique"
}
```

## Field rules

- **`id`** — `<PREFIX>-T-###` for tests, `<PREFIX>-I-###` for issues, `<PREFIX>-B-###` for
  blockers. Each persona owns its prefix (see persona files). The Director re-keys to global
  `TC-###` / `DEF-###` at consolidation; keep your local scheme stable within a run.
- **`location`** — required for every issue. Static findings need `file`+`line`(+`symbol`).
  Browser findings need `url`+`action_trace`. A finding that cannot be located is `speculative`
  and belongs in `detailed_findings`, not `issues_found`.
- **`evidence_excerpt`** — quote the real artifact. **Never claim something ran that did not.**
  In static mode this is code you read. In web mode it is a console line, HTTP status, or
  screenshot reference. If you have no evidence, the finding is `speculative`.
- **`oracle_violated`** — every real bug violates a consistency oracle (see `heuristics.md` →
  FEW HICCUPPS). Naming it is how you prove it is a bug and not an opinion.
- **`severity` vs `likelihood` vs `confidence`** — three independent axes. Severity is
  impact-if-it-happens. Likelihood is how often the trigger occurs. Confidence is how sure you
  are the bug is real. A P0/low-likelihood/confirmed finding and a P2/high/confirmed finding are
  triaged differently. See `severity-rubric.md`.
- **`component`** — the dedup key. Two personas reporting the same root cause at the same
  component must produce the **same** `component` string so the Director can merge them and
  count agreement.

## Null results are correct results

Returning **zero issues** is a valid, good outcome for sound code. Do not invent findings to
fill `issues_found`. Instead, make `coverage.passed_checks` substantial: list what you
exercised that worked. A persona that reports "0 issues, here are the 14 scenarios I verified
pass" is more valuable than one that pads three speculative P3s.

## Cap and rank

Rank `issues_found` by `severity × likelihood × confidence` and return at most your **top 15**.
If you found more, say so in `notes` and keep the highest-value ones. Do not bury a P0 under a
pile of P3s.
