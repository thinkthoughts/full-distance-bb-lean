# RLT-HASSANA-001B — Frozen execution plan

Frozen 2027-01-01 before execution. Code and expectations: `001B/tools/`, digests in `001B/FREEZE-SHA256SUMS`. A later code change is a deviation: both versions, the reason and the earlier output are kept.

## Tools

| Tool | Source pin | Executable SHA-256 |
|---|---|---|
| Lean 4.27.0-rc1 | `2fcce7258eeb6e324366bc25f9058293b04b7547`, official release archive `0de337b3…a8832` | `8fadc3ed92cc9decb94c96ee9c0876e91e03a3a5e69138f32114f02789e2766c` |
| Mathlib | `fdddb3ea2c8c35de4455e033bc2a5df4d3a391ee`, compiled files from the Mathlib cache | dependency revisions match the lake manifest |
| lean4export | `590dec59d93ab6becdf16fdd8aee5abbb99cb856` (tag v4.27.0), built unmodified with the pinned Lean | `aba1469d4ec9ba98c42fbdc634b400fa2bac1028a79c613a25970786002a69ca` |
| OxiLean 0.1.7 | `906967a92fe89636fbf6c03b4baba748c0d30345`, RLT lockfile `7a4e22b0…6a13`, Rust 1.97.0 | `3da2217d5472811c74afec93ec96cdeb7ccf73b89cc7724da4276a2d58f6ce7f` |
| Nanoda | `7aa17cf6d5aca6a298db935f5a317076db2d1e25`, RLT per-declaration harness, variant `pinned` | `693e601e28147e7f2c4a3652c77a67381c3a9c30242af2a238fd47a73ac8c3ef` |
| Stim 1.16.0 | PyPI, diagnostic only | — |

Known before the run:

- lean4export's `v4.27.0-rc1` tag writes a text format, and the first NDJSON commit writes 3.0.0; both checkers refused those on a smoke file. The v4.27.0 tag writes 3.1.0, which both read.
- OxiLean targets exports from Lean 4.37.0-rc1. This header is outside its pinned target, so its results are reported as *outside the pinned header*.
- The OxiLean executable differs from the informational reference digest in the RLT SDK (`f6b54318…4ab0`). Source, lockfile and Rust version match.
- Mathlib's compiled files come from its cache. Lean's own check covers the library modules on top of them. OxiLean and Nanoda recheck the exported dependencies.
- RV-DEV-018 is open and Lean 4.27.0-rc1 is outside its version table. **Dependency completeness is NOT_ASSESSED for every engine.**

## 001B-1 obligations

| ID | PASS when |
|---|---|
| L1 | All 66 gross and 25 two-gross library modules compile |
| L2 | Lean reports only `propext`, `Classical.choice`, `Quot.sound` under every theorem those modules declare |
| L3 | For the 24 targets in `TARGETS.json`, the axioms in the export have those names and the same statements as in the pinned toolchain's own library |
| L4, L5 | OxiLean, respectively Nanoda, verifies each target and everything it rests on |
| L7 | Recorded only: compiled objects against publisher receipts |

Verdicts come from per-declaration output. Exit status is recorded and carries no verdict. PASS here covers general library theorems and gives no status to H1, H2 or H2-F.

## 001B-2 obligations, per circuit file

A0 bytes · A1 parse and census · A2 placement (C8) · A3 noiseless determinism (C10) · A4 backward sweep equals forward propagation for every generator · A5 a sampled noiseless branch is silent · A6 code, observables and final checks (C12) · **W** witnesses · **E** column effects · E5 no silent logical of cost 1 or 2 · **N** counts · S Stim diagnostic.

Predictions: A, E5 and N pass; all six physical witnesses pass; Stim agrees. The column comparison with Lean tables and the two-gross Lean witness literals are BLOCKED from the start.

A W result combines the swept effect with stabilizer-simulated branches (four per gross witness, two per two-gross witness). A4's two algorithms share one author and parser, so they guard against coding slips and leave shared misreadings to the reviewer.

## Limits

One process at a time. Host: 2 CPUs, 7 GiB memory, 60 GB free disk.

| | Per process |
|---|---|
| Wall time | 7,200 s |
| Data memory | 6 GiB |
| OxiLean | `corpus` preset: 2²⁶ work units and 30 s per declaration |
| Nanoda | 1 GiB stack, one thread |
| Total 001B | 12 h wall, 40 GB disk |

Reaching a limit gives BLOCKED, INCOMPLETE or UNSUPPORTED. One rerun with a stated larger limit is allowed; both results are kept.

## Evidence

Committed: result JSON, per-module measurements, raw checker output (compressed), logs of failures, deviations. Exports and compiled objects are recorded by digest and size. Circuit-derived tables are recorded by digest and regenerate from pinned inputs.

## Stop

Commit, push, and stop for independent acceptance.
