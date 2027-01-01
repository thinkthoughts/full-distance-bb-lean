# RLT-HASSANA-001A — Statements, fault models and correspondence requirements

Status: DRAFT for owner review. Freezing this file is a gate for 001B and 001C. Sources read statically at Git `7583c7b…`, dataset `e276ece…` and manuscript v1; Lean, Stim and the circuits stayed unexecuted.

Labels: **[O]** independent observation from acquired bytes; **[P]** publisher-reported.

## 1. Headline statements [O: text of released source]

| Target | Qualified name | Source | What the statement quantifies over |
|---|---|---|---|
| H1 physical | `PauliBridge.QuantumDistance.end_to_end_both` | `gross/PauliBridge/QuantumDistanceBoth.lean` | X and Z: `SourceDistanceExactly inputBytes 432 circuit 12` |
| H1 fault model | `LeanBB.GrossCertified.exact_distance_both` | `gross/LeanBB/GrossCertified.lean` | `ExactDistance grossX.model 12 ∧ ExactDistance grossZ.model 12` |
| H2 fault model | `TwoGross512.Certified.exact_distance_both` | `two_gross/TwoGross512/Certified.lean` | `ExactDistance RawX.model 18 ∧ ExactDistance RawZ.model 18` |
| H2 physical | **MISSING** | — | README, dataset card and manuscript §5.2/App. G describe it; released source, package manifest and receipts contain no such theorem |
| H3 | **MISSING** | — | Supporting lemma names appear in manuscript App. I; the final distance theorem is unnamed |

General theorems carrying the physical interpretation: `Physical.branch_failure_iff`, `Physical.distance_exact_of_frame`, `Concrete.Linear.frame_exact_of_projected_export`. All three are released and circuit-independent.

### The two-gross gap

`TwoGross512.Certified.exact_distance_both` is a theorem about two finite column tables. Its statement mentions neither circuit bytes nor a circuit. `frame_exact_of_projected_export` is released inside `gross/PauliBridge`, and both of its uses are `FullX.circuit` and `FullZ.circuit`, the gross circuits. Among the 60,580 entries of `two_gross/PACKAGE_MANIFEST.json` and the 4,686 receipt rows, zero Lean modules correspond to source bytes, interpreter, export checks or reference checks for two-gross. The gross instance also fixes a register of 2⁹ = 512 wires, while the two-gross circuits use 576, so a separate instantiation is required.

Receiving the advertised bundles would therefore support the H2 fault-model theorem and leave the H2 physical claim BLOCKED. This is missing evidence; the truth of the claim is untested.

## 2. Meaning of "distance" in each layer [O]

| Layer | Fault unit | Failure predicate | Points to check |
|---|---|---|---|
| `ExactDistance` (column table) | one column index, unit cost | detector XOR = 0 and observable XOR ≠ 0 | Lists may repeat a column or use several columns from one location. This enlarges the set quantified over, so the lower bound is conservative |
| `FrameDistanceExactly` | one `(location, pauli)` pair | zero detectors, nonzero observables in the packed frame interpreter | Locations must be distinct; allowed codes are X:1, Z:2, one-qubit 1–3, two-qubit 1–15 |
| `DistanceExactly` | same | some outcome list with nonzero trace, zero detectors, nonzero observables | Initial state is `zeroState`; the theorem `x_exact_for_input` extends to any nonzero-trace input with zero accumulators |
| `SourceDistanceExactly` | same | as above, plus a command list whose rendering equals `inputBytes ++ [10]` | Existential over command lists; see C3 |

The gross docstring states that circuit-to-column extraction is performed by Stim outside `exact_distance_both`. For gross, `end_to_end_both` bypasses that step. For two-gross, the released evidence leaves it in place.

## 3. Fault-model inventory

| Quantity | Gross X / Z | Two-gross X / Z | Publisher figure |
|---|---|---|---|
| Qubits used [O] | 432 / 432 | 576 / 576 | agrees |
| `TICK` lines [O] | 67 / 67 | 512 / 512 | agrees |
| CNOTs [O] | 6,912 | 51,840 | agrees |
| Measurement records [O] | 1,872 | 15,840 | agrees |
| Detectors / observables [O] | 1,728 / 12 | 15,552 / 12 | agrees |
| Noise locations [O] | 21,888 | 243,072 | gross agrees with the Lean counter literal; two-gross is unstated |
| Physical alternatives [O] | 141,120 | 1,287,936 | agrees |
| Merged columns [P] | 44,352 | 268,942 / 267,146 | derivation scheduled for 001B-2 |

Cultivation [O]: 1,482 operations + 3,911 idle slots = 5,393 locations; 907 CNOTs; 91 T/T†; 220 records; 162 acceptance checks; 73 classically conditioned Paulis; every CNOT on nearest neighbours. JSON and QASM carry the same ordered operation list. The S proxy carries the same operations per layer with S for T. The idle count was read from the S proxy; `circuit.json` leaves idle allocation implicit.

**Alphabet discrepancy.** Manuscript App. I gives all 4,266 single-qubit locations three Paulis, resets included, for 27,943 alternatives. The dataset card and the S proxy give each of the 191 resets a single flip, for 27,561. After a reset, the two extra Paulis act as the flip or trivially, so the distance should coincide. The proof's alphabet still has to be read from the actual theorem and matched to one of the two.

## 4. Correspondence obligations

| ID | Obligation | State after 001A |
|---|---|---|
| C1 | Dataset bytes equal the bytes named by certification records | **PASS** for the four BB files (every record that carries a hash agrees). Cultivation agrees across dataset records; a Lean-side record is MISSING |
| C2 | Lean `inputBytes` literals equal the dataset bytes | BLOCKED: literals live in withheld `SourceXPart*`/`SourceZPart*`. Publisher states this identity is an external check |
| C3 | The rendered command list has one meaning: independent parser and Lean lowering agree on every operation, index and record reference | NOT_RUN. Uniqueness of parsing is outside the released theorems |
| C4 | Files end without a newline, and the theorem compares against bytes + `[10]` | Files confirmed newline-free [O]; literal side BLOCKED by C2 |
| C5 | Record order: absolute index = records so far − back-reference; detector index = order of appearance; coordinates are ignored | Drafted; to be frozen |
| C6 | Location order: file order, then target order; two-qubit channels count one location per pair | Drafted; counts agree with the gross Lean counter literal |
| C7 | Pauli codes: bit 0 X, bit 1 Z on the first target; bits 2, 3 on the second | Drafted from `Concrete.inject` |
| C8 | Noise placement: after CNOT and reset, before readout, idle channel each layer | NOT_RUN: a placement audit of file text is scheduled for 001B-2 |
| C9 | Every physical alternative maps to one column or to no effect, preserving the logical effect | NOT_RUN; two-gross proof MISSING |
| C10 | Noiseless detectors and observables vanish on every supported branch | Gross modules withheld; two-gross proof MISSING; independent check scheduled for 001B-2 |
| C11 | Each published witness is valid for its own subject | NOT_RUN. The gross Lean literals and dataset `*_failure.json` are **different** 12-fault sets [O], so both need checking. Two-gross Lean witnesses are column indices whose map is withheld |
| C12 | The observables are 12 independent logical operators of the stated code, and the detectors are legitimate checks of it | NOT_RUN. A distance theorem accepts detectors and observables as given |

Cultivation-specific, all BLOCKED on the proof package:

| ID | Obligation |
|---|---|
| K1 | The theorem's circuit is `f6d295c9…584a`, or a hashed design with a checked map to it. The manuscript also cites a separate "design" hash `290b39a9…7c98` |
| K2 | T and T† are exact; the S proxy serves only as a side reference |
| K3 | Target state: `code.json` says T† is encoded and a fixed logical-X frame yields T. The manuscript's orthogonal component is `a1 − ω⁷a0`. Freeze one convention |
| K4 | Measurement fault = report flip × post-measurement Pauli, seven alternatives; conditioned Paulis are noisy whether or not they act |
| K5 | Acceptance = all 162 parities zero; noiseless acceptance is satisfiable and yields the target state |
| K6 | Projection onto the [[19,1,5]] code defines failure and stays outside acceptance |
| K7 | The exclusion covers all sets of at most four faults at distinct locations |

## 5. Trust inventory of released Lean source [O]

- Zero occurrences outside comments of `sorry`, `admit`, `native_decide`, `axiom`, `opaque`, `unsafe`, `extern`, `implemented_by`, `ofReduceBool`, `trustCompiler` or `skipKernelTC` in the 134 released modules. Withheld modules are unscreened.
- 19 textual uses of `decide +kernel` in released modules. Large reductions rely on the kernel's accelerated natural-number arithmetic, which second checkers must support.
- Custom elaborators read external fixtures while compiling (eight calls in released modules). The kernel checks the resulting terms; the match between fixture files and intended data rests on hashes.
- Axiom lists (`propext`, `Classical.choice`, `Quot.sound`) are [P], from receipts. 23 gross receipts lack exit codes and axiom fields, and 276 bridge receipts lack axiom fields, so H4 needs a fresh closure check.
