# RLT-HASSANA-001B — Resource measurements and full-replay estimate

Full certificate replay was **not attempted**; its inputs are missing. Host: 2 vCPUs (Xeon, 2.10 GHz), 7 GiB memory, one process at a time.

## Measured

| Step | Wall | Peak resident memory |
|---|---:|---:|
| Gross library, 66 modules | 192 s | 3.4 GiB (one module) |
| Two-gross library, 25 modules | 100 s | 3.5 GiB (one module) |
| Lean axiom audit, gross | 51 s | 4.7 GiB |
| OxiLean, largest run (whole gross library, 75 MB export) | 15 s | 0.2 GiB |
| Nanoda, slowest run (whole two-gross library, 21 MB export) | 38 s | 1.1 GiB |
| Circuit audit, two-gross file | 233 s | 2.5 GiB |
| Mathlib cache and dependencies on disk | — | 3.6 GiB |

Much of Lean's resident memory is shared, file-mapped Mathlib data.

## Estimate for the full Lean build

Publisher receipts sum to 103.5 h. On modules timed by both sides, this host took 0.67 (gross) and 0.90 (two-gross) of the publisher's time.

| Package | Publisher hours | Scaled to this host |
|---|---:|---:|
| Gross, with bridge | 70.4 | about 47 |
| Two-gross | 33.1 | about 30 |
| **Total, one process** | **103.5** | **about 77** |

Treat this as an order of magnitude. Library modules are mostly short and dominated by loading Mathlib; certificate modules do heavy kernel computation and may scale differently.

**Unknown, and to be measured first:** memory for the largest certificate and bridge modules, compiled size of the bridge and two-gross packages (gross alone is recorded at 4.0 GB), full export size, and second-checker time on certificates.

## Proposed order once bundles arrive

1. Verify every file against the published manifests.
2. **Pilot:** build the ten slowest modules by receipt from each package, plus ten random ones. Record time and memory.
3. Export one certificate module and run both checkers on it.
4. Set limits and concurrency from those figures, and have them reviewed.
5. Run the gross replay, then two-gross.

Planning figure until the pilot: 8 cores, 32 GB memory, 100 GB free disk. Running four modules at once would bring the build to roughly a day if memory allows.
