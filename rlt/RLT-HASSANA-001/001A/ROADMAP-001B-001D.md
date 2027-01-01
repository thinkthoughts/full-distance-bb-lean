# RLT-HASSANA-001 — Execution roadmap for 001B–001D

Status: PROPOSED. Each item opens only on recorded owner authorization. Predictions in the preregistration stand as registered.

## Availability after 001A

| Lane | Registered target | State |
|---|---|---|
| 001B-1 library replay | supports H1, H2, H4 | READY once tools are pinned |
| 001B-2 independent circuit audit | H5, upper-bound halves of H1 and H2 | READY once mappings C3–C8 are frozen |
| 001B-3 gross replay | H1, H4 | BLOCKED: gross bundles |
| 001B-4 two-gross fault-model replay | part of H2 | BLOCKED: two-gross bundles |
| 001B-5 two-gross physical bridge | H2 as registered | BLOCKED: bridge proof absent from the published manifest |
| 001C cultivation | H3 | BLOCKED: whole proof package |
| 001D controls | H6 | Manifest can be drafted; execution follows its parent lane |

## 001B

**Environment.** Isolated, credential-free, network off after dependency fetch; subject mounted read-only. Pins: Lean `v4.27.0-rc1` (tag resolves to `2fcce725…7547`), Mathlib `fdddb3ea…91ee`, and the eight transitive revisions in the manifests. Record installed binary hashes. OxiLean, Nanoda and the exporter: choose, pin and smoke-test on a small theorem before use.

**001B-1 Library replay.** Build the 66 gross and 25 two-gross modules on the publisher's library lists; all are import-complete in the released tree. Output: compile results, fresh axiom closure of `branch_failure_iff`, `distance_exact_of_frame`, `frame_exact_of_projected_export` and the local-cost theorems, then second-checker replay. PASS here covers general theorems only.

**001B-2 Independent circuit audit.** From dataset bytes alone, with an RLT parser and Pauli-frame propagator:
1. audit noise placement and idle coverage layer by layer;
2. confirm all noiseless detectors and observables are deterministic and zero;
3. replay all four dataset failure sets and both gross Lean witnesses;
4. derive all 141,120 and 1,287,936 alternatives per file, merge equal effects, and compare column counts with 44,352 and 268,942 / 267,146;
5. check code matrices, k = 12 and observable independence (C12).

This can establish distance ≤ 12 and ≤ 18 for the files. Lower bounds stay with the replay lanes.

**001B-3 Gross replay.** On receipt: screen archives, compare every file with the published manifests and the per-group digests in `ARTIFACT-MANIFEST.json`, compare `inputBytes` with dataset bytes (C2), then build `LeanBB.GrossCertified` and `PauliBridge.QuantumDistanceBoth`, and export and replay the closures.

**001B-4 Two-gross fault-model replay.** Same procedure for `TwoGross512.Certified`. Report as a fault-model result. Compare `RawX.model` and `RawZ.model` with the 001B-2 columns; agreement gives an independently computed, unproved link to the circuit.

**001B-5 Two-gross physical bridge.** Needs publisher modules equivalent to gross `Source*`, `Full*`, `Backward*`, `ExportCheck*` and `Reference*`. Writing that bridge in RLT would be new proof construction and needs a dated amendment.

**Cost guide (publisher-reported compile seconds from receipts).**

| Package | Summed seconds | Hours | Longest module |
|---|---:|---:|---:|
| Gross | 216,272.5 | 60.1 | 447.9 s |
| Gross bridge | 37,115.7 | 10.3 | 357.2 s |
| Two-gross | 119,049.3 | 33.1 | 50.1 s |
| Total | 372,437.5 | 103.5 | |

The gross sum omits 23 untimed modules. Gross compiled objects are recorded at 4.0 GB. Peak memory is unreported, so 001B-1 should measure it before limits are fixed. Proposed starting limits: 2 h and 16 GB per module, 200 GB disk, with exhaustion recorded as BLOCKED. Second-checker cost is unknown.

## 001C

**Gate.** Full Lean source, generated data, circuit instance, witness, final theorem name, dependency locks, hashes and usage terms.

1. Close K1–K7 by reading the theorem before building it.
2. Replay the lower bound and the witness through the same checkers as 001B.
3. Validate the five-Z witness independently with exact arithmetic in Z[ω]; report the method's limits.
4. Report acceptance (44 of 1,024, publisher-reported) separately from distance.

**Available before the gate opens, if authorized:** exact-arithmetic witness validation and noiseless-acceptance check on `circuit.json`, and a [[19,1,5]] static code check. These address the upper bound only.

## 001D

Draft control families; freeze the manifest, including exact mutations, before execution.

| ID | Mutation | Boundary | Expected | Depends on |
|---|---|---|---|---|
| N1 | One byte of a circuit file | SHA-256, then Lean byte binding | reject | binding: 001B-3 |
| N2 | Swap reset basis R/RX | reference check | reject | 001B-3 |
| N3 | Reverse one CNOT | independent determinism or column check | reject | 001B-2 |
| N4 | Drop one record from a detector | independent audit | reject or changed model | 001B-2 |
| N5 | Drop one noise location | location count and export coverage | reject | 001B-2, 001B-3 |
| N6 | Count a two-qubit Pauli as two faults | cost convention check | reject | 001B-2 |
| N7 | Remove one fault from each witness | witness replay | reject | 001B-2 |
| N8 | Alter a logical or detector bit in a column | `sparseColumnCheck` | reject | 001B-4 |
| N9 | Corrupt one certificate fixture | hash, then kernel | reject | 001B-3, 001B-4 |
| N10 | Weaken `≠ 0` or reduce d in the conclusion | statement comparison | reject as a different theorem | 001B-1 |
| N11 | Add an axiom under a familiar name | axiom closure | reject | 001B-1 |
| N12 | Present a stale object or receipt | runner provenance check | reject | 001B-1 |
| N13 | Present the two-gross column theorem as the physical theorem | statement comparison | reject | source text only |
| N14 | S for T | theorem-subject comparison | reject | 001C |
| N15 | Four-fault subset of the cultivation witness | exact evaluation | reject | 001C |
| P1 | Reorder commuting gates in one layer | independent column set | accept, with byte binding changed | 001B-2 |
| P2 | Different valid 12-fault witness | witness replay | accept | 001B-2 |

Publisher-run controls (three gross build failures recorded with exit code 1, three two-gross kernel theorems) are [P] and stay separate from RLT controls.

Acceptance needs a second implementation or independent reviewer for C3–C12, and a replay on frozen inputs separate from developer output.

## Decisions requested

1. Accept, amend or return the 001A records.
2. Freeze mappings C3–C8.
3. Authorize 001B-1, 001B-2, both, or neither while bundles are outstanding.
4. Choose how to treat H2: keep it registered as physical distance with the bridge BLOCKED, or append an amendment reporting the fault-model result separately.
5. Decide whether and when to send the outreach request in preregistration §5, extended to name the two-gross bridge and the final cultivation theorem.
