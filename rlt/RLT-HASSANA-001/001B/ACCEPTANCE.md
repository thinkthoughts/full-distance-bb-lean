# RLT-HASSANA-001B — Independent acceptance steps

Status: NOT_RUN. Use a separate machine and, preferably, a reviewer who took no part in 001B. Keep outputs apart from `evidence/`.

## 1. Check the seal

```sh
cd rlt/RLT-HASSANA-001/001B
sha256sum -c SHA256SUMS
git show a3b28fa:rlt/RLT-HASSANA-001/001B/FREEZE-SHA256SUMS | sha256sum -c -
```

The second command confirms that the frozen files are unchanged since before execution.

## 2. Circuit audit

Needs Python 3.11+, numpy, Stim 1.16.0, and the archived dataset (`archive/owner_archive.py`). About ten minutes.

```sh
python3 tools/selftest.py
for s in gross-X gross-Z two_gross-X two_gross-Z; do
  python3 tools/circuit_audit.py $s DATASET REPO OUT --stim $([ $s = gross-X ] && echo --controls)
done
```

Expect the same statuses, including FAIL for A2, and the same digests. Timings and memory will differ.

## 3. Library replay

Build the tools at the pins in `EXECUTION-PLAN.md` into one folder `TOOLS`: `lean/`, `lean4export-310/`, `oxi/` (rlt-oxi-001 `baseline.sh`), `nanoda/` (rlt-rv `backends/nanoda/build.sh pinned`). Extract upstream commit `7583c7b` to `W/subject`, then in `W/subject/gross` run `lake exe cache get` for the Mathlib modules it imports.

```sh
P=W/subject/gross/.lake/packages
python3 tools/lean_build.py W/subject/two_gross TOOLS/lean/bin/lean $P W/build-two_gross
python3 tools/lean_build.py W/subject/gross     TOOLS/lean/bin/lean $P W/build-gross
python3 tools/deviations/replay_d1.py W/subject TOOLS $P W/work W/out
```

Compare object, export and statement digests with `evidence/`. Checker executables may differ in digest on another machine; record their source, lockfile and toolchain.

## 4. Questions for judgment

1. Do mappings C3–C8 match the Stim documentation and the publisher's Lean semantics? Both RLT algorithms share one parser, so a shared misreading would pass A4.
2. A2: accept the two explanations, or amend C8?
3. Is the C10 argument in `FROZEN-MAPPINGS.md` sound?
4. Do the theorem statements in `tools/TARGETS.json` say what `RESULTS.md` implies?
5. Is OxiLean's use outside its pinned header acceptable as supporting evidence?
6. Was D1 handled properly?

Record PASS, FAIL, BLOCKED or NOT_RUN per item, with reasons. Accepting 001B leaves H1, H2, H2-F and H3 BLOCKED.
