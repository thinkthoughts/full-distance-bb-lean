"""RLT-HASSANA-001B-2 circuit library, written for this audit. Standard library and numpy only.

Implements frozen mappings C3-C8 (001B/FROZEN-MAPPINGS.md). Three separate algorithms:
  backward()  transpose sweep: sensitivity of every detector/observable to X and Z at each location
  forward()   bit-parallel forward propagation of every single-Pauli generator
  Tableau     stabilizer simulation with real measurement randomness, for state-level replay
"""
import re

import numpy as np

CHANNEL = {"X_ERROR": 0, "Z_ERROR": 1, "DEPOLARIZE1": 2, "DEPOLARIZE2": 3}
ALLOWED = {0: (1,), 1: (2,), 2: (1, 2, 3), 3: tuple(range(1, 16))}
NAMES = {"R", "RX", "M", "MX", "CX", "DETECTOR", "OBSERVABLE_INCLUDE", "TICK"} | set(CHANNEL)
LINE = re.compile(r"([A-Z_0-9]+)(?:\(([^)]*)\))?((?: [^ ]+)*)")
INT = re.compile(r"0|[1-9]\d*")


class Refused(ValueError):
    pass


def ints(tokens):
    if not all(INT.fullmatch(t) for t in tokens):
        raise Refused("non-canonical integer target")
    return [int(t) for t in tokens]


class Circuit:
    """ops: flat list of (kind, payload..., line). Locations, records and detectors get absolute indices (C3-C6)."""

    def __init__(self, data):
        text = data.decode("ascii")
        self.newline_terminated = text.endswith("\n")
        self.lines = text[:-1].split("\n") if self.newline_terminated else text.split("\n")
        self.ops, self.loc, self.ndet, self.nrec, self.obs_ids = [], [], 0, 0, set()
        qmax = -1
        for n, line in enumerate(self.lines):
            m = LINE.fullmatch(line)
            if not m or m[1] not in NAMES:
                raise Refused(f"line {n}: unsupported text")
            name, arg, t = m[1], m[2], m[3].split()
            if name == "TICK":
                if arg is not None or t:
                    raise Refused(f"line {n}: TICK takes nothing")
                self.ops.append(("TICK", n))
                continue
            if name in ("DETECTOR", "OBSERVABLE_INCLUDE"):
                rec = []
                for x in t:
                    k = re.fullmatch(r"rec\[-([1-9]\d*)\]", x)
                    if not k or int(k[1]) > self.nrec:
                        raise Refused(f"line {n}: bad record reference")
                    rec.append(self.nrec - int(k[1]))
                if len(set(rec)) != len(rec):
                    raise Refused(f"line {n}: repeated record reference")
                if name == "DETECTOR":
                    self.ops.append(("DET", self.ndet, rec, n))
                    self.ndet += 1
                else:
                    self.ops.append(("OBS", ints([arg or ""])[0], rec, n))
                    self.obs_ids.add(int(arg))
                continue
            q = ints(t)
            if not q or ((arg is None) != (name not in CHANNEL)):
                raise Refused(f"line {n}: bad argument or empty targets")
            qmax = max(qmax, *q)
            if name in ("CX", "DEPOLARIZE2"):
                if len(q) % 2 or len(set(q)) != len(q):
                    raise Refused(f"line {n}: pair targets must be disjoint")
                pairs = list(zip(q[::2], q[1::2]))
            elif len(set(q)) != len(q):
                raise Refused(f"line {n}: repeated target")
            if name == "CX":
                self.ops.append(("CX", pairs, n))
            elif name in CHANNEL:
                if not 0 < float(arg) < 1:
                    raise Refused(f"line {n}: probability outside (0, 1)")
                k, first = CHANNEL[name], len(self.loc)
                self.loc += [(k, a, b, n) for a, b in pairs] if k == 3 else [(k, a, a, n) for a in q]
                self.ops.append(("NOISE", first, len(self.loc), n))
            else:
                self.ops.append((name, q, self.nrec, n))
                if name in ("M", "MX"):
                    self.nrec += len(q)
        self.nq, self.nobs = qmax + 1, len(self.obs_ids)
        if self.obs_ids != set(range(self.nobs)):
            raise Refused("observable indices are not 0..k-1")

    def alternatives(self):
        return sum(len(ALLOWED[k]) for k, *_ in self.loc)


def backward(c):
    """(gen, problems). gen[l] = effects of X1, Z1, X2, Z2 at location l, as ints: bits [0,ndet) detectors, then observables.
    problems lists resets, readouts or starts where some output is random in the noiseless circuit (C10)."""
    sx, sz, rec = [0] * c.nq, [0] * c.nq, [0] * c.nrec      # outputs flipped by an X / a Z on the qubit from here on
    gen, problems = [None] * len(c.loc), []
    for op in reversed(c.ops):
        k = op[0]
        if k == "DET" or k == "OBS":
            bit = 1 << (op[1] + (c.ndet if k == "OBS" else 0))
            for r in op[2]:
                rec[r] ^= bit
        elif k == "CX":
            for a, b in reversed(op[1]):
                sx[a] ^= sx[b]
                sz[b] ^= sz[a]
        elif k == "NOISE":
            for l in range(op[1], op[2]):
                _, a, b, _ = c.loc[l]
                gen[l] = (sx[a], sz[a], sx[b], sz[b])
        elif k == "M" or k == "MX":
            for i, q in enumerate(op[1]):
                # An output with the conjugate sensitivity after the readout is randomised by the readout.
                if (sz if k == "M" else sx)[q]:
                    problems.append((op[-1], q, "output random at readout"))
                if k == "M":
                    sx[q] ^= rec[op[2] + i]
                else:
                    sz[q] ^= rec[op[2] + i]
        elif k == "R" or k == "RX":
            for q in op[1]:
                if (sz if k == "R" else sx)[q]:
                    problems.append((op[-1], q, "output random at reset"))
                sx[q] = sz[q] = 0
    for q in range(c.nq):
        if sz[q]:                                            # initial state |0>: only Z-type support is deterministic
            problems.append((-1, q, "output random at start"))
    return gen, problems


def effect(g, p):
    return (g[0] if p & 1 else 0) ^ (g[1] if p & 2 else 0) ^ (g[2] if p & 4 else 0) ^ (g[3] if p & 8 else 0)


def forward(c, block=4096):
    """Same generators as backward(), by forward frame propagation of 4 generators per location, in blocks."""
    n, out = len(c.loc), []
    for lo in range(0, n, block):
        hi = min(n, lo + block)
        w = (4 * (hi - lo) + 63) // 64
        x = np.zeros((c.nq, w), np.uint64)
        z = np.zeros((c.nq, w), np.uint64)
        rec = np.zeros((c.nrec, w), np.uint64)
        res = np.zeros((c.ndet + c.nobs, w), np.uint64)
        started = False
        for op in c.ops:
            k = op[0]
            if k == "NOISE":
                for l in range(max(lo, op[1]), min(hi, op[2])):
                    started = True
                    _, a, b, _ = c.loc[l]
                    for j, (m, q) in enumerate(((x, a), (z, a), (x, b), (z, b))):
                        i = 4 * (l - lo) + j
                        m[q, i >> 6] ^= np.uint64(1 << (i & 63))
            elif k == "DET" or k == "OBS":
                if op[2] and started:
                    res[op[1] + (c.ndet if k == "OBS" else 0)] ^= np.bitwise_xor.reduce(rec[op[2]], axis=0)
            elif not started:
                continue
            elif k == "CX":
                p = np.array(op[1])
                x[p[:, 1]] ^= x[p[:, 0]]
                z[p[:, 0]] ^= z[p[:, 1]]
            elif k == "M" or k == "MX":
                rec[op[2]:op[2] + len(op[1])] = (x if k == "M" else z)[op[1]]
            elif k == "R" or k == "RX":
                x[op[1]] = 0
                z[op[1]] = 0
        bits = np.unpackbits(res.view(np.uint8).reshape(res.shape[0], -1), axis=1, bitorder="little")[:, :4 * (hi - lo)]
        cols = np.packbits(bits, axis=0, bitorder="little").T.tobytes()
        s = len(cols) // (4 * (hi - lo))
        v = [int.from_bytes(cols[i * s:(i + 1) * s], "little") for i in range(4 * (hi - lo))]
        out += [tuple(v[4 * i:4 * i + 4]) for i in range(hi - lo)]
    return out


class Tableau:
    """Aaronson-Gottesman stabilizer state, packed by qubit column. Rows 0..n-1 destabilizers, n..2n-1 stabilizers."""

    def __init__(self, n, rng):
        self.n, self.rng = n, rng
        self.x = np.zeros((n, 2 * n), bool)
        self.z = np.zeros((n, 2 * n), bool)
        self.r = np.zeros(2 * n, bool)
        i = np.arange(n)
        self.x[i, i] = True
        self.z[i, i + n] = True

    def h(self, q):
        self.r ^= self.x[q] & self.z[q]
        t = self.x[q].copy()
        self.x[q] = self.z[q]
        self.z[q] = t

    def cx(self, a, b):
        x, z = self.x, self.z
        self.r ^= x[a] & z[b] & ~(x[b] ^ z[a])
        x[b] ^= x[a]
        z[a] ^= z[b]

    def pauli(self, q, p):
        if p & 1:
            self.r ^= self.z[q]
        if p & 2:
            self.r ^= self.x[q]

    def _phase(self, x1, z1, x2, z2):
        """Exponent of i (mod 4) from multiplying Pauli columns x1,z1 (single row) into x2,z2 (many rows)."""
        x1, z1, x2, z2 = (v.astype(np.int8) for v in (x1, z1, x2, z2))
        g = np.where(x1 & z1, z2 - x2, np.where(x1, z2 * (2 * x2 - 1), np.where(z1, x2 * (1 - 2 * z2), 0)))
        return g.sum(axis=0, dtype=np.int64)

    def mz(self, q):
        n, st = self.n, np.flatnonzero(self.x[q, self.n:])
        if len(st):
            p = int(st[0]) + n
            rows = np.flatnonzero(self.x[q])
            rows = rows[rows != p]
            xp, zp = self.x[:, p:p + 1].copy(), self.z[:, p:p + 1].copy()
            if len(rows):
                ph = self._phase(xp, zp, self.x[:, rows], self.z[:, rows]) + 2 * self.r[rows] + 2 * int(self.r[p])
                self.r[rows] = (ph % 4) >= 2
                self.x[:, rows] ^= xp
                self.z[:, rows] ^= zp
            self.x[:, p - n], self.z[:, p - n], self.r[p - n] = xp[:, 0], zp[:, 0], self.r[p]
            self.x[:, p] = self.z[:, p] = False
            self.z[q, p] = True
            self.r[p] = bool(self.rng.integers(2))
            return bool(self.r[p])
        x, z, ph = np.zeros((n, 1), bool), np.zeros((n, 1), bool), 0
        for i in np.flatnonzero(self.x[q, :n]):
            a, b = self.x[:, i + n:i + n + 1], self.z[:, i + n:i + n + 1]
            ph += int(self._phase(a, b, x, z)[0]) + 2 * int(self.r[i + n])
            x ^= a
            z ^= b
        return ph % 4 >= 2


def sample(c, faults, rng):
    """One physical branch with the given faults applied as unitaries. Returns (fired detectors, flipped observables).
    Outcomes are sampled with their Born probabilities, so the returned branch has nonzero probability."""
    t, rec, at = Tableau(c.nq, rng), [], dict(faults)
    fired, obs = set(), set()
    for op in c.ops:
        k = op[0]
        if k == "CX":
            for a, b in op[1]:
                t.cx(a, b)
        elif k == "NOISE":
            for l in range(op[1], op[2]):
                if l in at:
                    kind, a, b, _ = c.loc[l]
                    t.pauli(a, at[l] & 3)
                    if kind == 3:
                        t.pauli(b, at[l] >> 2)
        elif k in ("M", "MX", "R", "RX"):
            for q in op[1]:
                if k in ("MX", "RX"):
                    t.h(q)
                m = t.mz(q)
                if k in ("R", "RX") and m:
                    t.pauli(q, 1)
                if k in ("MX", "RX"):
                    t.h(q)
                if k in ("M", "MX"):
                    rec.append(m)
        elif k in ("DET", "OBS") and sum(rec[r] for r in op[2]) % 2:
            (fired if k == "DET" else obs).symmetric_difference_update({op[1]})
    return fired, obs


def legal(c, faults):
    """C6/C7 legality: known location, allowed Pauli code for its channel, all locations distinct."""
    if len({l for l, _ in faults}) != len(faults):
        return "repeated location"
    for l, p in faults:
        if not 0 <= l < len(c.loc):
            return "unknown location"
        if p not in ALLOWED[c.loc[l][0]]:
            return "Pauli outside the channel"
    return None


def judge(c, gen, faults, weight):
    """Witness verdict by frame effect. 'witness' needs legality, the stated cost, silence and a logical flip."""
    if why := legal(c, faults):
        return why
    if len(faults) != weight:
        return "wrong cost"
    e = 0
    for l, p in faults:
        e ^= effect(gen[l], p)
    if e & ((1 << c.ndet) - 1):
        return "detector fires"
    return "witness" if e >> c.ndet else "no logical flip"
