# QA Heuristics Library (shared)

Concrete, executable testing techniques. Personas cite these by name. This is the difference
between "test the input validation" (vibes) and a deterministic value-generation algorithm.

Sources: Bach's Heuristic Test Strategy Model (HTSM), Bolton & Bach FEW HICCUPPS oracles,
Hendrickson/Lyndsay/Emery Test Heuristics Cheat Sheet, Whittaker's tours, Buwalda's soap-opera
testing.

---

## 1. SFDIPOT — product coverage (what to sweep)

Walk these dimensions against the feature under test. Report which you swept in
`coverage.sfdipot_swept`. Gaps you skip on purpose are disclosure, not failure.

- **Structure** — code modules, config files, non-executable assets (sample data, help text),
  packaging, licenses.
- **Function** — every function and sub-function; calculations; time-related behavior
  (timeouts, periodic events, time zones, holidays); security functions (rights per user class,
  encryption, front-end vs back-end enforcement); startup/shutdown; error handling (detection,
  recovery, every error message); interactions **between** functions; testability hooks
  (diagnostics, logs, asserts).
- **Data** — inputs and outputs; preset/default data; persistent data (modes, states,
  settings); interdependent data; sequences and combinations (ordering, sorted vs unsorted);
  cardinality (zero / one / many / max / open-limit; uniqueness of keys); big and little sizes;
  invalid / noise / corrupted data; the data lifecycle (create → access → modify → delete).
- **Interfaces** — user interfaces; system interfaces (logs, other programs, disk, network);
  API/SDK; import/export.
- **Platform** — external hardware; external software (OS, concurrent apps, drivers, fonts);
  embedded third-party libraries; resource footprint (memory, file handles).
- **Operations** — user roles and attributes; physical environment; common use patterns;
  **disfavored use** (ignorant, mistaken, careless, malicious); extreme-but-intended use.
- **Time** — input/output timing (delays, intervals); fast/slow input; changing rates (spikes,
  bursts, hangs, bottlenecks, interruptions); concurrency (multi-user, threads, shared data).

---

## 2. HTSM Quality Criteria — risk lenses (which kind of bug to hunt)

Each persona owns one or more. This is what stops all personas from secretly re-testing
Capability.

- **Capability** — does it do what it should? (correctness, sufficiency)
- **Reliability** — robustness over time; error handling; **data integrity** (no loss/corruption); safety.
- **Usability** — learnability, operability, **accessibility**.
- **Charisma** — aesthetics, polish, delight.
- **Security** — authentication, authorization per privilege level, privacy, holes.
- **Scalability** — scales up **and down**.
- **Compatibility** — across apps, OS, hardware, and **earlier versions of itself**; footprint.
- **Performance** — speed and responsiveness under realistic load.
- **Installability** — install/upgrade/uninstall; config side effects; missing-component detection.
- **Development** — supportability, testability, maintainability, portability, **localizability**, observability.

---

## 3. Nine general test techniques (the method, not the name)

- **Function testing** — identify every function; define how you'd know it works; test one at a
  time; verify it does what it should **and NOT what it shouldn't**.
- **Domain testing** — find all data processed (outputs too); pick boundary / typical /
  convenient / invalid / best-representative values; test combinations; force the full range of
  outputs to occur.
- **Stress testing** — find overload-vulnerable subsystems; hit them with huge/complex
  structures, high load, long runs, low memory.
- **Flow testing** — do one thing after another end-to-end; **do NOT reset between actions**;
  vary timing and sequencing; try parallel threads. (This rule alone finds state-pollution bugs
  single-shot tests never hit.)
- **Claims testing** — collect every claim (SLA, EULA, ads, specs, help text, tooltips);
  clarify the vague ones; test each.
- **User testing** — identify user roles; simulate each systematically (it's easy to think
  you're like a user when you're not); vary roles, not just one.
- **Risk testing** — imagine what could go wrong; focus on what matters most; design a test to
  reveal each; consult past bug reports (see `risk-triage.md`).
- **Scenario testing** — a compelling story of someone who matters doing something that matters,
  with meaningful, complex interactions.
- **Tool-supported testing** — automated coverage, oracles, change detectors, data generators.

---

## 4. Classic technique micro-recipes

- **Boundary Value Analysis (BVA)** — for each range `[min, max]` test `min-1, min, min+1,
  nominal, max-1, max, max+1`. For collections test `0, 1, many, max, max+1`.
- **Equivalence Partitioning (EP)** — split each input/output domain into valid and invalid
  classes; one representative per class; **each invalid class gets its own test** — never
  combine two invalid inputs, they mask each other.
- **State-transition** — enumerate states, events, transitions; test every valid transition;
  then fire **every invalid event in every state** (the bug farm); test sequences that re-enter
  a state.
- **Pairwise / combinatorial** — when parameters combine (browser × role × locale ×
  feature-flag), cover all **pairs** rather than the full cross product — most interaction bugs
  involve ≤2 parameters.
- **Error guessing** — seed from the product's own bug history and the attack data below; ask
  "where have developers historically been wrong in *this* codebase?"

---

## 5. Hendrickson attack data (literal test inputs)

Use these exact values so bug reports carry reproducible inputs, not "invalid data".

- **Numbers** — `0`, `-1`, `32767 / 32768` (2^15), `65535 / 65536` (2^16),
  `2147483647 / 2147483648` (2^31), `4294967295 / 4294967296` (2^32), scientific notation
  (`1e10`), negatives, floats where ints expected, comma vs European decimal (`1,000` / `1,5`),
  leading zeros, `+` prefix. Then re-run the **calculations** with all of these.
- **Strings** — empty; single space; leading/trailing/multiple spaces; very long (255, 1000,
  2048+); accented (`café`), CJK (`日本語`), RTL (`العربية`), emoji (`👨‍👩‍👧`), zero-width
  chars; delimiters and specials `` space * ? / \ | < > , . ( ) [ ] { } ; : ' " ! `` ; newlines/
  tabs; SQL/HTML/JS-injection-shaped strings; unicode homoglyphs.
- **Dates/Times** — timeouts; client/server clock skew; time zones; DST transition days; leap
  day; `Feb 30`; `Feb 29` in a non-leap year; `dd.mm.yyyy` vs `mm/dd/yyyy`; 12h vs 24h; year
  boundaries; far-future / far-past.
- **Files/Paths** — name > 255 chars; special chars in name; non-existent; already-exists; no
  disk space; write-protected; locked; remote; corrupted; wrong/spoofed content-type; double
  extension.
- **Web** — Back button; refresh mid-operation; bookmark while logged out; URL/param tampering;
  multiple tabs/instances; JS off; cookies off; injection in inputs; 200%/400% zoom; keyboard
  only.
- **General heuristics** — **Goldilocks** (too big / too small / just right); **CRUD** every
  entity; **Interruptions** (logoff, shutdown, kill, disconnect, hibernate, timeout, cancel
  mid-flight); **Starvation** (max out CPU / memory / network / disk); **Position** (start /
  middle / end); **Selection** (some / none / all); **Count** (zero / one / many); **Follow the
  Data** (trace one datum through the whole pipeline, checking integrity at each hop);
  **Configurations** (resolution, network speed, memory).

---

## 6. FEW HICCUPPS — consistency oracles (how a finding proves it's a bug)

Every reported bug must name the oracle it violates: `Inconsistent with <oracle>: <evidence>`.
This is the single strongest guard against opinion-ware findings.

The product should be consistent with:

- **F**amiliar problems — it should NOT repeat known classic failures.
- **E**xplainability — behavior we can't explain is suspect.
- **W**orld — facts of the real world.
- **H**istory — its own past behavior (**the regression oracle**).
- **I**mage — the org's desired reputation.
- **C**omparable products — how peers behave.
- **C**laims — specs, docs, ads, help text, tooltips.
- **U**sers' expectations — reasonable user mental models.
- **P**roduct — internal self-consistency (**same behavior for equivalent features/paths** —
  e.g. Edit dialog validates email but Create dialog does not).
- **P**urpose — implicit and explicit intent.
- **S**tatutes and Standards — laws, regulations, WCAG, RFCs, etc.

`History`, `Product`, and `Claims` are all mechanically checkable by the agent itself.

---

## 7. Exploratory tours (traversal charters)

Assign distinct tours to distinct personas so they traverse the same feature differently:

- **Guidebook** — follow the docs exactly; flag every divergence (Claims oracle).
- **Money** — walk the demo / sales-pitch features end to end.
- **Landmark** — pick key features; visit them in varying orders.
- **Intellectual** — ask the hardest questions (largest inputs, most complex documents, extreme configs).
- **FedEx** — pick a datum and follow it everywhere it travels (input → storage → transform → display → export).
- **Garbage Collector** — methodical screen-by-screen, dialog-by-dialog spot check.
- **Saboteur** — do the operation, then undermine its resources mid-flight (kill network, fill disk, revoke permission).
- **Back Alley** — the least-used features.
- **Obsessive-Compulsive** — repeat every action twice; undo/redo everything.
- **Couch Potato** — accept every default; provide minimum input.

---

## 8. Soap-opera testing (long-chain accumulated state)

Write one condensed, exaggerated episode of real life where production bugs actually live:

1. Cast a specific character with history ("a payroll admin mid-migration with 3 open corrections").
2. Chain 8–15 realistic-but-extreme events end to end — corrections, cancellations, role
   changes, concurrent edits, month-end boundary crossing.
3. Escalate: every step builds on residue from the previous one. **Never reset.**
4. Verify data integrity at the end of the whole saga, not per step.
