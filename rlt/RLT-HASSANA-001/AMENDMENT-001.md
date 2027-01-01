# RLT-HASSANA-001 — Amendment 001

Date: 2027-01-01 (America/Denver). Registered before any 001B execution, on owner direction of the same day. Append-only: `PREREGISTRATION.md` and all 001A records keep their bytes. Where this amendment is silent, the preregistration governs.

## 1. H2 and H2-F

**H2 is unchanged.** Its registered text stands: two-gross X/Z memory, [[288,12,18]], *each exact physical fault distance 18*. It needs a theorem about the circuit files. Its status is **BLOCKED**, because the two-gross circuit bridge is missing from the release (001A record 002, finding 1).

**H2-F is registered separately:**

> The two finite fault models `TwoGross512.RawX.model` (268,942 columns) and `TwoGross512.RawZ.model` (267,146 columns) each have `ExactDistance` 18, as stated by `TwoGross512.Certified.exact_distance_both`.

Rules:

1. A PASS for H2-F is reported as a fault-model result. It supports no status for H2.
2. Agreement between the RLT-derived columns and the publisher's columns, once available, would be a computed link between H2-F and the circuits. It would be reported beside H2 and would leave H2 BLOCKED.
3. H2-F starts **BLOCKED** on the two-gross bundle. Prediction: conditional PASS, informed by publisher receipts.
4. Informed registration: H2-F was written after reading the source and receipts.

H1 keeps both readings as registered: the physical theorem `end_to_end_both` is the claim, and the column theorem is supporting.

## 2. Three separate results for circuit evidence

| Result | What it establishes | What it leaves open |
|---|---|---|
| **W** legal physical witness | The listed faults are allowed, sit at distinct locations, fire no detector and flip a logical: distance ≤ d for that file | The lower bound |
| **E** complete column effects | The full map from every physical alternative to its effect, by an RLT program | Equality with the Lean tables, until those are released |
| **N** aggregate column count | Two integers agree | Everything about individual columns |

N never stands in for E, and E never stands in for a comparison with the Lean tables. Control N18 demonstrates equal counts with different columns.

## 3. Obligation RA-1: reset-alphabet equivalence — UNPROVED

The manuscript allows X, Y and Z at each of the 191 cultivation resets (27,943 alternatives). The dataset card and S proxy allow one flip (27,561).

> **RA-1.** For the circuit `f6d295c9…584a` with the registered acceptance and failure predicates, the least number of faults in an accepted logical failure is the same under both reset alphabets.

Informal reason to expect it: directly after preparing |0⟩, Z acts as the identity and Y as X up to phase, and likewise for |+⟩ with X and Z exchanged. This is an argument and **has the status UNPROVED**. Discharge needs a reviewed or checked proof that covers noise placement directly after the reset, global phase in the exact T semantics, and the one-fault-per-location cost. Until then, a theorem over one alphabet is reported for that alphabet only.

## 4. Preserved blockers

| Item | Status |
|---|---|
| Gross bundles (H1 lower bound and physical theorem) | BLOCKED |
| Two-gross bundles (H2-F) | BLOCKED |
| Two-gross circuit bridge (H2) | BLOCKED |
| Cultivation proof package (H3) | BLOCKED |
| Lean `inputBytes` literals against file bytes (C2) | BLOCKED |
| RA-1 | UNPROVED |

Checker results stay as they come. UNSUPPORTED, INCOMPLETE and refused inputs are reported per checker and target. They are never converted into PASS, and a limit met by a checker is never evidence against a theorem.

## 5. Authorization and boundaries

Authorized: 001B-1 (library replay and axiom audit) and 001B-2 (independent circuit audit), with the frozen mappings, limits and controls in `001B/`. Full certificate replay waits for bundles and a reviewed resource estimate. New physical-bridge proof construction, cultivation execution, author contact and upstream changes are outside this authorization. Everything produced is developer evidence; independent acceptance is NOT_RUN.
