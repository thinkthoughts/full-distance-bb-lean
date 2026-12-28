# RLT-HASSANA-001 — Independent verification of AI-discovered full-distance quantum circuits

**Registration:** 2026-12-28  
**Status:** REGISTERED · execution NOT AUTHORIZED · independent acceptance NOT_RUN  
**Program:** RLT-FRO / quantum.sister.now  
**Subject:** Hassana Labs; Chlon and Chlon, *Proof-Gated Agents Discover Full-Distance Quantum Error-Correction Circuits* (2026, as cited in the upstream README).

## 1. Frozen initial subject and disclosures

- Upstream: https://github.com/leochlon/full-distance-bb-lean
- Fork: https://github.com/thinkthoughts/full-distance-bb-lean
- Initial Git subject: `7583c7b356fb837e9d3c5e14358b39ad2acf2207`.
- Circuit dataset: https://huggingface.co/datasets/leochl/full-distance-bb-circuits (revision and file hashes **not yet locked**).
- Upstream README reports Lean 4 v4.27.0-rc1 and Mathlib `fdddb3ea`; resolve the complete dependency pins during intake.
- Prior exposure: public announcement, dataset documentation excerpt, repository metadata and README were read; no theorem, circuit, certificate, or verification execution has been performed for this registration. Predictions below are informed by those disclosures, not blinded.
- Missing materials: generated gross/two-gross certificates and data (~0.69 GB according to upstream), and the cultivation proof and its dependencies, offered on request. Their absence is an access blocker, not a failed theorem.
- Reported repository license is CC BY-NC 4.0. Establish permission and redistribution terms for separately supplied materials; private originals remain private unless explicitly authorized.

## 2. Claims, scope and predictions

| ID | Registered target | Prediction |
|---|---|---|
| H1 | Gross X/Z memory, [[144,12,12]], each exact physical fault distance 12 | Upstream reports PASS; conditional replication expected, not established |
| H2 | Two-gross X/Z memory, [[288,12,18]], each exact physical fault distance 18 | Same |
| H3 | 42-qubit real-T cultivation ending in [[19,1,5]], exact accepted logical-failure distance 5 | Conditional PASS expected if full proof is supplied and correctly linked; unresolved |
| H4 | Final theorem dependency closure contains no unapproved axioms or admissions | Expect standard Lean axioms only where claimed; verify actual closure independently |
| H5 | Exact released circuit bytes and independent interpretation correspond to formal subjects, fault locations and failure predicate | Uncertain until source-to-theorem audit |
| H6 | Negative controls prevent accepting wrong claims, changed inputs or invalid witnesses | Expect rejection at appropriate checking boundary; unsupported controls remain BLOCKED |

A distance d claim comprises both exclusion of all failures of weight less than d and existence of a failure of weight d, under a specified fault model, outcome convention and counting unit. For cultivation, distinguish accepted nonzero-probability branches, output-code projection, orthogonal logical-state component, and real T/T-dagger gates; a Clifford proxy is not sufficient. Do not silently assume that all possible physical noise, leakage, hardware fidelity or runtime acceptance rates are covered. Comparative superiority, priority/firstness, resource efficiency and AI discovery provenance are out of scope unless separately registered.

Expected gross theorem identifiers include `PauliBridge.QuantumDistance.end_to_end_both` and gross `exact_distance_both`; expected two-gross identifier `TwoGross512.Certified.exact_distance_both`. Confirm exact qualified names, statements, physical bridges and dependencies on intake. The reported cultivation path-sum lemma alone does not establish the concrete distance theorem.

## 3. Approval gates and phases

Every phase requires a recorded owner authorization and pinned inputs; this registration authorizes no build, subject execution, or result publication beyond registration itself. Amendments are append-only and dated before the affected execution. No silent exclusions or retroactive acceptance edits.

### 001A — Intake and correspondence registration

1. Lock Git commit/tree, dataset immutable revision, SHA-256 of each retained artifact, version/license/source provenance and transfer boundaries.
2. Inventory source, proof/certificate/receipt/data files, toolchain/dependency revisions and stated claims; classify each artifact as present, missing or access-restricted.
3. Acquire separately supplied bundles without running them; screen archives for path traversal, links, executables, credentials and unexpected file sizes. Record original hashes and contents read-only. Request explicit consent for any public redistribution.
4. Before semantic tests, freeze independent mappings for circuit serialization, operation and qubit indices, detector/measurement ordering, scheduling, allowed faults, location counting, postselection and logical failure. Include every target circuit, or register the missing portion as BLOCKED.
5. Freeze execution plans, resource bounds and test manifests before 001B/001C. Intake PASS means completeness for its declared subset only; missing essential evidence blocks affected replay but does not block unrelated targets.

### 001B — Gross and two-gross replay

- Build clean pinned baseline in isolated, credential-free environments with read-only subject input and bounded writable output; do not execute arbitrary upstream scripts outside isolation.
- Independently identify and check physical-level statements and the fault-model bridge, not just symbolic distance certificates. Audit transitive axioms, admissions, native evaluation and custom trusted extensions; distinguish standard logical axioms from additional computational trust.
- Replay exported theorem closure with Lean, genuine independently installed OxiLean and Nanoda, pinning executables, versions, export/translation methods and hashes. Verify that the submitted theorem and its dependency closure are the ones replayed. Record unsupported declarations/constructs as BLOCKED, not a checker success.
- Independently validate minimum-weight witnesses and mapping from the released physical circuits to fault-model columns (including duplicates, zero effects, count conventions, and all applicable alternatives). An independently implemented validator should not reuse the subject parser/transformer as its oracle. If a full mapping is computationally infeasible, report scope and distinguish samples from complete confirmation.

### 001C — Cultivation replay

- Gate: receive full Lean proof, circuit instance, generated supporting data and witness with stable hashes and usage permission.
- Establish the concrete theorem covers the actual released circuit, exact real-T semantics and all declared fault locations (reported 5,393); audit measurement branches, acceptance checks and output-code projection, including satisfiable acceptance and the claimed target state.
- Replay lower-bound theorem and five-fault witness through the same checker protocol. Independently validate the witness using exact arithmetic/semantics or a separately justified certified method, reporting limits. Compare the JSON and QASM representations with the theorem subject where available. Never substitute a Stim S-gate proxy for real-T proof.
- Separately report the minimum fault result, the noise assumptions, and any simulated acceptance rates; do not infer a hardware result or estimate logical failure probability from distance alone.

### 001D — Adversarial and independent acceptance

Freeze negative control manifest *before* opening its execution gate. Candidate families: source byte changes; gate/coordinate/index/order mutations affecting the claim; detector parity or logical observable change; real-T to S substitution; fault-location omission or changed weight convention; invalid five-fault or gross/two-gross witness; weakened failure predicate or theorem conclusion; altered certificate/receipt; missing or counterfeit axiom or proof dependency; stale artifact replay. Include benign semantic-preserving changes as positive controls where defined. Each control needs an expected outcome, tested boundary and rationale; acceptance of a genuinely valid changed proof is not automatically a checker defect.

The final runner must not mistake a stale artifact, build exit code, printed PASS or a weakened proposition for the registered theorem. Require a second implementation or independent reviewer for critical correspondence checking and planted-audit adjudication. Separate developer outputs from an independent replay on frozen inputs and tools; disclose shared dependencies, personnel overlap, and independent checker limitations. No claim of independent human review without it.

## 4. Adjudication and evidence

Report each target × obligation × checker individually as PASS, FAIL, BLOCKED or NOT_RUN:

- PASS: the frozen obligation is established and required evidence is retained.
- FAIL: a completed applicable check contradicts the obligation, or a required negative control is improperly accepted.
- BLOCKED: essential artifact, capability, scope or resource prerequisite is missing; reason is recorded.
- NOT_RUN: check not attempted/authorized.

No global PASS if required obligations are FAIL, BLOCKED or NOT_RUN. Partial/conditional conclusions explicitly identify scope and missing evidence. Do not treat incompatibility of a checker with an export as a false mathematical theorem.

Evidence: manifest with SHA-256, source and tool provenance, full commands, exit status, stdout/stderr, wall time and peak memory, theorem statements and axiom closure, checker receipts, witness and correspondence reports, controls and independent adjudication. Keep developer and acceptance archives separate; produce redacted public evidence only after license/privacy review. Document failed attempts, deviations, and resource exhaustion. Independent acceptance starts NOT_RUN.

## 5. Outreach request

Ask Hassana Labs for the frozen gross/two-gross generated certificate/data bundles and the full cultivation proof bundle, including exact theorem identifiers, theorem-instance/circuit binding, all dependency locks, source revision, hashes, build/export instructions, witness, licenses and permission to publish independently generated verification reports. Research contact published at https://hassana.io/about/#contact.

This protocol evaluates reproducibility and claim correspondence, not the credibility of an individual or AI vendor. No author approval or collaboration is claimed.

## 6. Initial status

001A: NOT_RUN · 001B: NOT_RUN · 001C: NOT_RUN · 001D: NOT_RUN. Registration only. Next gate: owner review and approval of 001A intake.
