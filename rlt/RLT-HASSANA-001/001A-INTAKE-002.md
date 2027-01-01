# RLT-HASSANA-001A — Artifact intake, record 002

Date: 2026-12-31 (America/Denver). Branch `rlt-hassana-001`, starting from `23c39541caba70ddd4846d8c9593cc116258b7fd`. Owner direction: complete the registered artifact intake, push, and stop for independent review. This record appends to record 001; the preregistration and record 001 are byte-identical to the starting commit.

Prepared by Claude (Anthropic, Opus 5.6) as developer output. Independent acceptance: **NOT_RUN**.

Labels: **[O]** independent observation computed from acquired bytes. **[P]** publisher-reported.

## Result

| 001A item | Proposed status | Basis |
|---|---|---|
| Public Git, dataset and manuscript acquired and hashed | PASS | 158 + 50 + 1 files |
| BB circuit bytes against certification records | PASS | four files, all hash-bearing records agree |
| Cultivation circuit against a certification record | BLOCKED | dataset records agree; Lean-side record is missing |
| Source, statement and dependency inventory | PASS for released source | 134 modules, 1,052 declarations |
| Generated gross and two-gross bundles | BLOCKED | 134,030 files needed by the final builds are missing |
| Two-gross circuit-level proof | BLOCKED | absent from source, package manifest and receipts |
| Real-T cultivation proof | BLOCKED | entire package missing |
| Semantic mappings, plans and controls | DRAFTED | owner freeze pending |

Overall, 001A is ready for review with the public subset complete and the essential proof material BLOCKED. H1–H6 stay unadjudicated. 001B, 001C and 001D: NOT_RUN.

## Findings for review

1. **The two-gross physical theorem is missing from the release.** README, dataset card and manuscript say Lean carries distance 18 to the circuit files. The cited theorem, `TwoGross512.Certified.exact_distance_both`, concerns column tables, and the published file list for the promised bundle contains zero circuit-bridge modules. Obtaining that bundle would leave registered target H2 partly BLOCKED. This is a gap in evidence; the claim itself is untested. Details: `001A/CORRESPONDENCE-REQUIREMENTS.md` §1.
2. **The four BB circuits reconcile.** Independently computed SHA-256 values equal every publisher record that carries one. Published location, alternative, detector, record, CNOT and layer counts also reproduce from the text.
3. **Cultivation has two fault alphabets.** The manuscript counts three Paulis on each reset (27,943 alternatives); the dataset card and S proxy use one flip (27,561). The distance should coincide, and the theorem's choice needs reading.
4. **Gross has two witnesses.** The Lean 12-fault literals and the dataset failure files are different sets for both bases. Each needs its own validation.
5. **The manuscript's gross manifest hash differs from the release.** It prints `8911c8aa…8d9`; the released manifest and `CERTIFIED.json` agree on `b0c4c00a…2ecd`.

## Circuit reconciliation [O]

| File | SHA-256 computed from acquired bytes | Publisher records |
|---|---|---|
| `gross_d12_432q/X.stim` | `499213d69c0d5fadaefb9ce447d697aca5062c21babcfebec9c2cbe0fc37fe91` | 8 of 8 match |
| `gross_d12_432q/Z.stim` | `fbfce213187535891d259c13d7c586227fed6c88f779516714b667ca0a98ceb4` | 7 of 7 match; `GROSS_Z_CERTIFIED.json` carries no circuit hash |
| `two_gross_d18_576q_512layers/X.stim` | `3ca529f3877037a5bb3058a9e1f97c67a44f022dfcf53b2962a77b7d946b0643` | 5 of 5 match |
| `two_gross_d18_576q_512layers/Z.stim` | `3672a5c7f359bf5718f89c5cc1b77b4922ce6c4b493b306c8f39ae6bdb6eb179` | 5 of 5 match |
| `cultivation_t_d5_42q/circuit.json` | `f6d295c9265457d06e0a995970b1720bea8daca4676e85c48b90718ba0b0584a` | 3 of 3 dataset records match; manuscript abbreviation consistent |

This replaces record 001's publisher-to-publisher comparison with a byte-level check. All records still come from one publisher. Byte agreement establishes file identity; the match to Lean's `inputBytes` literals remains BLOCKED because those literals are withheld.

## Artifact inventory [O]

- **Git** `7583c7b…`, tree `6a927a18…b3af`: 158 files, 34,654,693 bytes, all regular non-executable mode. Against publisher manifests: 139 match, 17 are unlisted, 2 differ. The two, `gross/lakefile.toml` and `two_gross/CERTIFIED.json`, are edits declared in `verify.py`. Upstream `main` still pointed to this commit at intake.
- **Dataset** `e276ece…`: 50 files, 234,354,353 bytes. All 46 `SHA256SUMS` entries match; the other four are `.gitattributes`, `README.md`, `SHA256SUMS` and `circuits.parquet`. All 50 match Hugging Face object identifiers, and all 21 index hashes match.
- **Manuscript** Zenodo 25296188 v1: 639,668 bytes, 21 pages, MD5 matches the deposit, SHA-256 `e4f0ca316d403f34dbfe453ae77d6bd23b2d6ae4e0938519039a85e933a783c4`. The deposit holds this one file.
- **Dependencies:** both packages pin the same nine revisions. Mathlib's own manifest at `fdddb3ea…` lists the same eight transitive revisions, and the Lean tag `v4.27.0-rc1` resolves to `2fcce725…7547`, as the receipts state.
- **Screening:** zero symlinks, native executables or credential patterns by the script's limited signatures. `verify.py` is the sole script with an interpreter line.

## Missing evidence

| Package | Files used by final builds | Recorded bytes |
|---|---:|---:|
| Gross, gross bridge and two-gross generated files | 134,030 | 687,692,922 |
| All withheld files on publisher lists, logs and provenance included | 143,582 | 774,373,393 |
| Two-gross circuit bridge | unlisted | unknown |
| Cultivation proof | unlisted | unknown |

The first row matches the README's 0.69 GB. Group-by-group counts and expected digests are in the manifest, so later deliveries can be checked. By import closure, `end_to_end_both` reaches 8,456 project modules, of which 96 are present; gross `exact_distance_both` reaches 7,205, of which 35 are present; two-gross reaches at least 1,074, of which 20 are present.

## Minor record discrepancies

- `two_gross/CERTIFIED.json` cites manifest hash `adadc624…ebc4`. That hash belongs to a withheld `MANIFEST.json`; the released `PACKAGE_MANIFEST.json` hashes to `24cfc144…c2e1`.
- `gross/CERTIFIED.json` states 298,718,620 source bytes; its manifest entries sum to 298,718,718, a difference of 98.
- 23 gross receipts lack exit codes and axiom fields; 276 bridge receipts lack axiom fields.
- `CITATION.cff` names Margaret Chlon; the manuscript names Maggie Chlon.

## Method, exposure and deviations

- Acquisition used public endpoints at the pinned revisions: Git over HTTPS, Hugging Face `resolve/<revision>`, and the Zenodo record API. Dataset transfer finished 2027-01-01T06:48:39Z; the manuscript was accepted at 06:51:12Z.
- Several requests returned HTTP 429. One manuscript request saved the 162-byte rate-limit page under the PDF's name; the MD5 check exposed it, the file was deleted, and the later download was verified. One dataset file succeeded on curl's automatic retry.
- Tools: Python 3.13.18, pyarrow for the index, git, curl, poppler. Early exploratory versions of the QASM reader and detector comparison were wrong and were corrected before the manifest was generated; the committed scripts produce the committed outputs.
- Circuit files were parsed as text for counts and literal comparisons. Upstream `verify.py`, Lean, Stim, fault propagation and sampling stayed unexecuted.
- The text readers were written after reading the publisher's Lean parser and dataset card. They reuse none of its code, and a reviewer should treat them as informed rather than blind.
- Dataset and manuscript bytes are kept outside Git. They sit in a temporary workspace, so a read-only owner archive at the pinned hashes is still needed for preregistration §3, 001A item 3. Redistribution permission is unrequested.
- No author contact took place, and upstream is unmodified.

## Files in this intake

- `001A/ARTIFACT-MANIFEST.json`: machine-readable manifest
- `001A/DECLARATION-INVENTORY.tsv`: released Lean declarations, by text scan
- `001A/CORRESPONDENCE-REQUIREMENTS.md`: statements, fault models, obligations
- `001A/ROADMAP-001B-001D.md`: proposed execution lanes and decisions
- `001A/scripts/`: generators
- `001A/SHA256SUMS`: digests of this record set

Regenerate with `python3 001A/scripts/build_manifest.py REPO HF_DIR HF_TREE_JSON ZENODO_RECORD_JSON PAPER_PDF OUT_DIR`. The Hugging Face tree listing and Zenodo record JSON come from their public APIs at the pinned identifiers.

**Stop point:** independent review. Proof construction, theorem replay and circuit execution await owner authorization.
