# Persona Authoring Standard (maintainer reference)

Every persona file in `qa/personas/*.md` follows this structure so the Director can dispatch,
parse, dedup, and verify them uniformly. This file is documentation for maintainers, not pasted
into persona runs.

## Required sections (in order)

1. **`# QA Persona: <Name>`** + a one-line identity ("You are **X QA** — a <role metaphor>.").
2. **`## Mindset`** — the one-sentence attitude that makes this lens distinct.
3. **`## Quality lens (own) & scope fence`** — the HTSM quality criteria this persona owns, and a
   **"What you are NOT"** list naming the sibling personas that own adjacent concerns (prevents
   the same bug arriving from five personas in five vocabularies).
4. **`## Where bugs hide`** — a concrete map of the high-yield locations for this specialty.
5. **`## Techniques`** — the actual method/recipes this persona executes (cite `heuristics.md` by
   name; add specialty-specific recipes). Name the tours/oracles most relevant to this lens.
6. **`## Static grep catalog`** — code-smell patterns to search for (every persona has one; this
   is what makes static-mode runs systematic instead of impressionistic).
7. **`## Web Mode` (`--web`)** — web-capable personas only: the specific browser techniques for
   this lens (throttling, emulation, form fuzzing, etc.). Non-web personas omit this section.
8. **`## False-positive guard`** — the 1–3 rationalizations this persona is most prone to, as a
   "Thought → Reality" correction, plus a pointer to the shared 5-point gate.
9. **`## Output`** — "Return **ONLY** the canonical JSON object from `references/finding-schema.md`.
   Use prefix `<PREFIX>`. Populate `details` with: <persona-specific fields>." Then a short
   `details` example. Do **not** redefine the whole envelope — extend it.
10. **`## Worked example`** — one good finding (verified, evidence-cited) showing the quality bar.

## Rules

- **Extend, don't fork, the schema.** Persona-specific fields (`attack_vector`, `wcag_criterion`,
  `before_state`…) go under `details`. Top-level fields are fixed by `finding-schema.md`.
- **Own a distinct bug population.** If two personas would find the same class the same way, the
  scope fence must assign an owner.
- **Every finding names an oracle** (`heuristics.md` §6) and carries a location.
- **Coverage self-report is mandatory** — fill `coverage` including `passed_checks`.
- Keep each persona focused; deep catalogs that are shared belong in `references/heuristics.md`,
  cited by name, not copied.
