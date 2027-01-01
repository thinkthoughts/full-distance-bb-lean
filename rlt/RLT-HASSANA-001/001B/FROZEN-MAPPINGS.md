# RLT-HASSANA-001B — Frozen correspondence mappings C3–C8

Frozen 2027-01-01 before 001B execution. Supersedes the drafts in `001A/CORRESPONDENCE-REQUIREMENTS.md` §4 for these items. Changes need a dated amendment. Scope: the four registered BB files.

**Exposure.** Written after reading the dataset card, the publisher's Lean parser and interpreter, and the 001A text counts. Informed, and implemented without publisher code.

## C3 Serialization

ASCII lines separated by one LF, each `NAME`, optional `(ARG)`, then single-space-separated targets. Accepted names: `R RX M MX CX X_ERROR Z_ERROR DEPOLARIZE1 DEPOLARIZE2 DETECTOR OBSERVABLE_INCLUDE TICK`. Integers are canonical decimals. Anything else is refused: `REPEAT`, inverted targets, other gates, repeated targets in one line, blank lines.

`R` prepares |0⟩ and `RX` prepares |+⟩, discarding the old state. `M` and `MX` are projective Z and X readouts; outcome 1 is the −1 eigenvalue. `CX a b` has control a and target b; pairs apply in listed order. The initial state is |0…0⟩.

## C4 File ending

The four files end without LF. Lean compares against the bytes plus one LF. The reader accepts both forms.

## C5 Records, detectors, observables

Records number from 0 in execution order, targets in listed order. `rec[-k]` is the record k places before the next one to be made. Detectors number from 0 in file order; coordinates carry no meaning. `OBSERVABLE_INCLUDE(j)` adds records to observable j. An output is the XOR of its records, expected 0 without faults.

## C6 Locations and cost

Locations number from 0 in file order, one per target for one-qubit channels and one per pair for `DEPOLARIZE2`. A fault is a pair (location, code). **Each fault costs 1**, including two-qubit Paulis. A fault set has distinct locations. The probability must lie strictly between 0 and 1 and otherwise has no effect on distance.

## C7 Pauli codes

Bit 0 is X and bit 1 is Z on the first qubit; bits 2 and 3 are X and Z on the second. Allowed: `X_ERROR` {1}, `Z_ERROR` {2}, `DEPOLARIZE1` {1,2,3}, `DEPOLARIZE2` {1,…,15}. Y is code 3; global phase is dropped.

## C8 Noise placement

A layer is the text between `TICK` lines; a final part without `TICK` counts if it holds operations or noise. In each layer a qubit has one of:

- `R` then `X_ERROR`, or `RX` then `Z_ERROR`
- `X_ERROR` then `M`, or `Z_ERROR` then `MX`
- `CX` then `DEPOLARIZE2` on the same ordered pair
- a single `DEPOLARIZE1`, if allocated and idle
- nothing, if unallocated

A qubit is **allocated** from the layer after its preparation up to and including the layer of its readout. Every allocated idle qubit must carry `DEPOLARIZE1`.

## Effects and verdicts

- **Effect** of a fault: the set of detectors and observables whose value it flips.
- **Column**: a distinct nonzero effect. Alternatives with equal effects merge. Zero effects are counted apart.
- **Canonical column text**: ascending detector tokens `D<i>`, then observable tokens `L<j>`, space-separated; lines sorted as text, each ended by LF; SHA-256 of the whole.
- **Silent logical failure**: no detector, at least one observable.

**C10 by sweep.** All gates are CNOTs, so Z-type and X-type parts of an output evolve separately. Sweeping backward, an output is deterministic when it has no X-type part at `R` or at the start, no Z-type part at `RX`, and no conjugate part at a readout. Each surviving part then ends on a +1 eigenstate, so the value is 0. A Pauli fault then flips exactly its swept effect on every branch, and some branch always has nonzero probability. This argument is an RLT reading, tested on toy circuits against exact state vectors; it is not a formal proof.
