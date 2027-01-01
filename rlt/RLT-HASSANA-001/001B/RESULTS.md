# RLT-HASSANA-001B-1 and 001B-2 — Developer results

Date: 2027-01-01. Freeze: commit `a3b28fa1edf4c702affd2092680ac8c82a850306`, pushed before execution. Prepared by Claude (Anthropic, Opus 5.6) as developer evidence. **Independent acceptance: NOT_RUN.**

## Registered targets

| Target | Status | What 001B adds |
|---|---|---|
| H1 gross physical distance 12 | **BLOCKED** | Upper half: two different legal 12-fault witnesses pass in each basis. General theorems replay. Lower bound and bound proof need the bundles |
| H2 two-gross physical distance 18 | **BLOCKED** | Upper half: one legal 18-fault witness passes in each basis. The circuit bridge is missing |
| H2-F two-gross fault-model distance 18 | **BLOCKED** | Library theorems it relies on replay. Certificates are missing |
| H3 cultivation | **BLOCKED** | None; outside this authorization |
| H4 dependency closure | Partial | Library theorems rest on the three standard axioms. Final theorems BLOCKED |
| H5 correspondence | Partial | C3–C8 applied to all four BB files; A2 below is FAIL as registered |
| H6 controls | Partial | 17 executed as expected, 5 waiting |

## 001B-1 Library replay

| ID | Obligation | Gross | Two-gross |
|---|---|---|---|
| L1 | Modules compile | PASS 66/66 | PASS 25/25 |
| L2 | Axiom names, by Lean | PASS, 1,472 theorems | PASS, 359 theorems |
| L3 | Axiom identities, 24 targets | PASS | PASS |
| L4 | OxiLean, *outside its pinned header* | PASS 16/16 | PASS 8/8 |
| L5 | Nanoda | PASS 16/16 | PASS 8/8 |
| L7 | Objects equal publisher receipts (recorded) | 66/66 | 25/25 |

Every compiled object is byte-identical to the publisher's receipt. That confirms the library receipts for these 91 modules; it says nothing about withheld modules.

Supplementary, chosen after the freeze: all 1,472 + 359 theorems were exported and both checkers verified each one with its exported dependencies. The two packages share several library modules, so the counts overlap.

**Limits.** Dependency completeness is **NOT_ASSESSED** (RV-DEV-018 open, Lean 4.27.0-rc1 unregistered). OxiLean targets Lean 4.37.0-rc1 exports. The exporter is the v4.27.0 tag built with the rc1 compiler. Mathlib objects came from its cache.

## 001B-2 Circuit audit

| ID | Gross X | Gross Z | Two-gross X | Two-gross Z |
|---|---|---|---|---|
| A0 bytes · A1 census | PASS | PASS | PASS | PASS |
| **A2 noise placement (C8)** | **FAIL** | **FAIL** | **FAIL** | **FAIL** |
| A3 noiseless outputs fixed at 0 | PASS | PASS | PASS | PASS |
| A4 backward = forward, all generators | PASS | PASS | PASS | PASS |
| A5 noiseless sampled branch | PASS | PASS | PASS | PASS |
| A6 code, k = 12, observables | PASS | PASS | PASS | PASS |
| E5 no silent logical of cost 1–2 | PASS | PASS | PASS | PASS |
| S Stim 1.16.0 diagnostic | PASS | PASS | PASS | PASS |

### A2 stays FAIL as registered

Every allocated idle qubit carries noise in all four files. The two causes differ:

- **Gross: wrong registered expectation.** I registered 67 layers. C8 gives 68, because the final readout follows the last of 67 `TICK` lines. Placement violations: 0. Record 002's "layer" agreement refers to `TICK` lines.
- **Two-gross: extra noise outside the frozen rule.** 2,304 idle locations per file act on helpers before first preparation or between uses. C8 excludes those. The files depolarize every idle qubit of the register in every layer. All 6,912 such alternatives have zero effect, by supplementary check, so the columns are unaffected.

Proposed for the reviewer: accept both as explained, or amend C8. The registered status changes only by that decision.

### Three separate results

**W — legal physical witnesses.** Each is silent, flips logicals, uses distinct locations, and agrees on sampled stabilizer branches.

| Witness | Cost | Logicals flipped | Status |
|---|---:|---|---|
| Gross X, dataset | 12 | 4 5 8 9 10 11 | PASS |
| Gross X, Lean literal | 12 | 4 5 8 9 10 11 | PASS |
| Gross Z, dataset | 12 | 0 1 3 7 8 9 | PASS |
| Gross Z, Lean literal | 12 | 0 1 3 7 8 9 | PASS |
| Two-gross X, dataset | 18 | 0 2 5 6 9 | PASS |
| Two-gross Z, dataset | 18 | 0 2 3 4 5 6 7 10 | PASS |
| Two-gross X and Z, Lean literals | 18 | — | BLOCKED: column table withheld |

**E — complete column effects, RLT side.** Every alternative was mapped. Comparison with the Lean tables is **BLOCKED**.

| File | Alternatives | Zero effect | Distinct columns | Column digest | Map digest |
|---|---:|---:|---:|---|---|
| Gross X | 141,120 | 6,408 | 44,352 | `d244e340…73ea` | `e1d8f4ed…127e` |
| Gross Z | 141,120 | 6,408 | 44,352 | `05a7c655…9ab5` | `26a86175…d27e` |
| Two-gross X | 1,287,936 | 44,259 | 268,942 | `fdc30054…a15a` | `c43ac5e2…2073` |
| Two-gross Z | 1,287,936 | 46,201 | 267,146 | `146e493c…f076` | `d1934baf…9aaf` |

Stim's column sets equal these sets exactly. Stim is the publisher's stated extractor, so its agreement is a useful diagnostic and a shared dependency. Equality with the Lean tables remains unestablished.

**N — aggregate counts.** All four equal the publisher's numbers. This is integer agreement only.

## Controls

17 control IDs ran as expected; `CONTROL-MANIFEST.json` lists them. N2, N8, N9, N14 and N15 wait for withheld material.

- **N18:** exchanging two detectors kept the count at 44,352 and changed the columns. Counts alone are insufficient.
- **N5 and N3:** dropping a noise location, or reversing one CNOT, left the **column set itself unchanged**. Placement and determinism checks caught them. A future comparison with the Lean tables therefore needs location coverage and the full map, beyond set equality.
- **N10 and N11a:** both checkers accept a weakened theorem and a theorem resting on a false axiom. The statement and axiom policies refuse them.

## Deviations

| ID | What happened | Handling |
|---|---|---|
| D1 | In replay run 1, controls N10 and N11a never compiled: the driver called Lean from the wrong root. Recorded UNEXPECTED | Run 1 kept in full. Corrected driver stored as `tools/deviations/replay_d1.py`, whole replay rerun. All 24 target results and export digests match run 1 |
| D2 | Registered gross layer count 67 conflicts with the frozen layer rule | A2 left as FAIL |
| D3 | Supplementary library replay and placement analysis were designed after the freeze | Labelled supplementary; no registered verdict rests on them |

## Open items preserved

RA-1 reset-alphabet equivalence: **UNPROVED**. C2 Lean literals against file bytes: BLOCKED. All blockers in Amendment 001 §4 stand. Resource findings: `RESOURCE-ESTIMATE.md`. Reviewer steps: `ACCEPTANCE.md`.
