# RLT-HASSANA-001A — Public metadata intake, record 001

Date: 2026-12-28. Owner direction: proceed without social outreach. Limited to read-only public metadata discovery following registration `4ae8f9d7e5a64c31b5ed3b8bb2bca0c2d4a3a082`. No proof, circuit, build, export or negative-control execution. No messages sent.

## Status

001A IN_PROGRESS / BLOCKED on full artifact acquisition. The metadata cross-check below is not independent verification of any claim. All later phases and independent acceptance NOT_RUN. Registration unchanged.

## Subject revisions

- Git: `7583c7b356fb837e9d3c5e14358b39ad2acf2207` in https://github.com/thinkthoughts/full-distance-bb-lean.
- Dataset: `e276eced5f7669fec8c98246bdf7e214f78ffada` observed in the public Files and versions UI. Immutable reference: https://huggingface.co/datasets/leochl/full-distance-bb-circuits/tree/e276eced5f7669fec8c98246bdf7e214f78ffada . UI reports 234 MB, ten BB schedule directories plus cultivation, CC BY-NC 4.0, and SHA256SUMS. Registered subject scope remains the gross 432q, two-gross 576q/512-layer, and 42q cultivation subjects only.
- Preprint: version v1, https://doi.org/10.5281/zenodo.25296188 (concept DOI 10.5281/zenodo.25296187). Record: https://zenodo.org/records/25296188 . Public deposit lists only `Chlon_2026_Proof_Gated_Agents_Full_Distance_QEC_Circuits.pdf` (639.7 kB; publisher MD5 `63b66482d2c5ee0b8cd91f4e1190967c`; CC BY 4.0). No proof bundle listed. PDF content not acquired or independently hashed.
- No independent Git tree enumeration or dataset file SHA-256 computation has yet been performed.

## Pinned Git metadata fetched

Identifiers below are Git blob SHA-1 values returned by GitHub at the pinned commit, not independently computed file SHA-256.

| Path | Git blob SHA-1 / status |
|---|---|
| `README.md` | `fdbeffa514982a55d63755f7d5bf1e3489dcbbec` |
| `gross/lean-toolchain` | `bd19bde0ce12df3a11c3f4fd0b7513c30693d72c` |
| `two_gross/lean-toolchain` | `bd19bde0ce12df3a11c3f4fd0b7513c30693d72c` |
| `gross/lake-manifest.json` | `3aefb1b3d046d7c32da71ea7f330a8a4b9d670c7` |
| `two_gross/lake-manifest.json` | `659062c8c4f9b72de9f302e49963f2c0f2638cf0` |
| `gross/CERTIFICATION_MANIFEST.json` | BLOCKED — fetch transport closed |
| `gross/CERTIFIED.json` | `f50973b20913f91d23f9e8db492199484f462f1e` |
| `two_gross/CERTIFIED.json` | `4a9aa0d9f65408779620006f540a344d095d30f4` |
| `gross/LIBRARY_MODULES.txt` | `191f38999a71d1cbe86b5eb5617f04111f2b07cc` |
| `two_gross/LIBRARY_MODULES.txt` | `186b9b375cd2250956d06710a4d3ba13913c2d72` |

Both lake manifests declare the same nine dependency revisions:

- mathlib: `fdddb3ea2c8c35de4455e033bc2a5df4d3a391ee`
- plausible: `b3dd6c3ebc0a71685e86bea9223be39ea4c299fb`
- LeanSearchClient: `5ce7f0a355f522a952a3d678d696bd563bb4fd28`
- importGraph: `cff9dd30f2c161b9efd7c657cafed1f967645890`
- proofwidgets: `ef8377f31b5535430b6753a974d685b0019d0681`
- aesop: `fa78cf032194308a950a264ed87b422a2a7c1c6c`
- Qq: `8920dcbb96a4e8bf641fc399ac9c0888e4a6be72`
- batteries: `c82094b2c4065eb1e3121a7e202cd8d7cc1bc66c`
- Cli: `726b98c53e2da249c1de768fbbbb5e67bc9cef60`

Both toolchain files specify `leanprover/lean4:v4.27.0-rc1`. The publisher receipts additionally identify Lean commit `2fcce7258eeb6e324366bc25f9058293b04b7547`. Actual installed toolchain, dependencies and independent checker binaries are unverified.

## Publisher checksum cross-check

Comparing the publisher's dataset SHA256SUMS (browser-visible at https://huggingface.co/datasets/leochl/full-distance-bb-circuits/blob/e276eced5f7669fec8c98246bdf7e214f78ffada/SHA256SUMS ) with the pinned Git CERTIFIED.json receipts, all four listed circuit SHA-256 strings match:

| Subject file | Both publisher sources report |
|---|---|
| gross_d12_432q/X.stim | `499213d69c0d5fadaefb9ce447d697aca5062c21babcfebec9c2cbe0fc37fe91` |
| gross_d12_432q/Z.stim | `fbfce213187535891d259c13d7c586227fed6c88f779516714b667ca0a98ceb4` |
| two_gross_d18_576q_512layers/X.stim | `3ca529f3877037a5bb3058a9e1f97c67a44f022dfcf53b2962a77b7d946b0643` |
| two_gross_d18_576q_512layers/Z.stim | `3672a5c7f359bf5718f89c5cc1b77b4922ce6c4b493b306c8f39ae6bdb6eb179` |

The manifest also lists the cultivation JSON, QASM, S-proxy, code, witness and acceptance files. The reported SHA-256 of cultivation/circuit.json (directory cultivation_t_d5_42q) is `f6d295c9265457d06e0a995970b1720bea8daca4676e85c48b90718ba0b0584a`. Neither the circuit bytes nor the formal binding have been verified.

These four agreements compare two sources controlled by the same publisher and are not independent checksum validation or theorem correspondence.

## Outstanding prerequisites

- Acquire exact pinned Git tree, dataset bytes and paper PDF in a controlled environment; independently enumerate and hash all retained bytes, validate manifest contents, map each registered subject and record discrepancies.
- Obtain generated certificate/data bundles for gross and two-gross; obtain full real-T cultivation proof and its generated dependencies. Confirm provenance, checksums and redistribution terms.
- Complete the registered independent semantic mappings, screening, controls and resource plans before any subsequent execution approval.
- No substantive result claimed. No tweet, Grok interaction or email sent.
