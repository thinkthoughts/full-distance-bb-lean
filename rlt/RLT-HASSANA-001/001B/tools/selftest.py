#!/usr/bin/env python3
"""Self-tests on generated toy circuits; no released circuit is read. backward = forward on random circuits;
the stabilizer simulator = exact state vectors; noiseless determinism verdict = exact outcome statistics."""
import itertools
import sys

import numpy as np
from rltcirc import ALLOWED, Circuit, Refused, Tableau, backward, effect, forward, judge, sample


def random_circuit(rng, nq, steps):
    L, rec = ["R " + " ".join(map(str, range(nq)))], 0
    for _ in range(steps):
        k, q = rng.integers(9), int(rng.integers(nq))
        a, b = map(int, rng.permutation(nq)[:2])
        L.append([f"CX {a} {b}", f"CX {a} {b}", f"CX {b} {a}", f"R {q}", f"RX {q}", f"M {q}", f"MX {q}",
                  f"DEPOLARIZE2(0.001) {a} {b}", [f"X_ERROR(0.001) {q}", f"Z_ERROR(0.001) {q}", f"DEPOLARIZE1(0.001) {q}"][rng.integers(3)]][k])
        rec += k in (5, 6)
        if rec and rng.integers(4) == 0:
            s = sorted(set(int(v) for v in rng.integers(1, rec + 1, 3)))
            L.append("DETECTOR(0) " + " ".join(f"rec[-{v}]" for v in s))
    if not rec:
        L.append("M 0")
    L.append("OBSERVABLE_INCLUDE(0) rec[-1]")
    return Circuit("\n".join(L).encode())


def exact(c, faults):
    """Every branch by state vectors: {(fired, flipped): probability}."""
    n, P = c.nq, {0: np.eye(2), 1: np.array([[0, 1], [1, 0]]), 2: np.diag([1, -1]), 3: np.array([[0, -1j], [1j, 0]])}
    H = np.array([[1, 1], [1, -1]]) / 2 ** .5
    def one(v, u, q):
        return np.moveaxis(np.tensordot(u, v, (1, q)), 0, q)
    def cx(v, a, b):
        v = v.copy(); i = [slice(None)] * n; i[a] = 1
        v[tuple(i)] = np.flip(v[tuple(i)], b - (b > a)); return v
    v0 = np.zeros((2,) * n, complex); v0[(0,) * n] = 1
    br, at = [(1.0, v0, (), frozenset(), frozenset())], dict(faults)
    for op in c.ops:
        new = []
        for p, v, rec, f, o in br:
            if op[0] == "CX":
                for a, b in op[1]: v = cx(v, a, b)
                new.append((p, v, rec, f, o))
            elif op[0] == "NOISE":
                for l in range(op[1], op[2]):
                    if l in at:
                        k, a, b, _ = c.loc[l]; v = one(v, P[at[l] & 3], a)
                        if k == 3: v = one(v, P[at[l] >> 2], b)
                new.append((p, v, rec, f, o))
            elif op[0] in ("M", "MX", "R", "RX"):
                cur = [(p, v, rec)]
                for q in op[1]:
                    nxt = []
                    for p1, v1, r1 in cur:
                        if "X" in op[0]: v1 = one(v1, H, q)
                        for m in (0, 1):
                            i = [slice(None)] * n; i[q] = 1 - m
                            w = v1.copy(); w[tuple(i)] = 0; pr = float((abs(w) ** 2).sum())
                            if pr > 1e-12:
                                w = w / pr ** .5
                                if op[0][0] == "R" and m: w = one(w, P[1], q)
                                if "X" in op[0]: w = one(w, H, q)
                                nxt.append((p1 * pr, w, r1 + (m,) if op[0][0] == "M" else r1))
                    cur = nxt
                new += [(a, b, r, f, o) for a, b, r in cur]
            else:
                if op[0] != "TICK" and sum(rec[r] for r in op[2]) % 2:
                    if op[0] == "DET": f = f ^ {op[1]}
                    else: o = o ^ {op[1]}
                new.append((p, v, rec, f, o))
        br = new
        if len(br) > 4096: return None
    out = {}
    for p, _, _, f, o in br: out[(f, o)] = out.get((f, o), 0) + p
    return out


def main():
    rng, n = np.random.default_rng(20270101), dict(frames=0, exact=0, deterministic=0, random=0, faulted=0, sampled=0)
    for trial in range(400):
        c = random_circuit(rng, int(rng.integers(2, 5)), int(rng.integers(5, 22)))
        g, bad = backward(c)
        assert g == forward(c, block=int(rng.integers(1, 9))); n["frames"] += 1
        law = exact(c, [])
        if law is None: continue
        n["exact"] += 1
        quiet = len(law) == 1 and next(iter(law)) == (frozenset(), frozenset())
        # backward() may also flag randomness that only cancels between outputs; a clean verdict must be exact.
        if not bad:
            assert quiet, c.lines
            n["deterministic"] += 1
            for l in range(len(c.loc)):
                for p in ALLOWED[c.loc[l][0]]:
                    e, r = effect(g[l], p), exact(c, [(l, p)])
                    want = (frozenset(i for i in range(c.ndet) if e >> i & 1), frozenset(i for i in range(c.nobs) if e >> (c.ndet + i) & 1))
                    assert r == {} or set(r) == {want}, (c.lines, l, p); n["faulted"] += 1
        else:
            n["random"] += 1
        fs = [(int(l), int(rng.choice(ALLOWED[c.loc[l][0]]))) for l in rng.permutation(len(c.loc))[:3]]
        law = exact(c, fs)
        for _ in range(6):
            f, o = sample(c, fs, rng)
            assert (frozenset(f), frozenset(o)) in law, c.lines; n["sampled"] += 1
    # repetition-code toy: distance 3, each rejection reason reachable
    toy = Circuit(b"R 0 1 2 3 4\nX_ERROR(0.01) 0 1 2\nCX 0 3 1 4\nCX 1 3 2 4\nM 3 4\nDETECTOR(0) rec[-2]\nDETECTOR(1) rec[-1]\nM 0 1 2\nOBSERVABLE_INCLUDE(0) rec[-1]")
    g, bad = backward(toy); assert not bad
    w = [(0, 1), (1, 1), (2, 1)]
    assert judge(toy, g, w, 3) == "witness" and judge(toy, g, w, 2) == "wrong cost" and judge(toy, g, w[:2], 2) == "detector fires"
    assert judge(toy, g, w + w[:1], 4) == "repeated location" and judge(toy, g, [(0, 2)], 1) == "Pauli outside the channel"
    assert judge(toy, g, [], 0) == "no logical flip"
    for text in (b"H 0", b"CX 0 0", b"M 0\nDETECTOR(0) rec[-2]", b"X_ERROR(0) 0", b"R 00", b"CX 0 1 1 2", b"", b"REPEAT 2 {\n}", b"M !0"):
        try: Circuit(text)
        except Refused: continue
        raise AssertionError(text)
    t = Tableau(1, rng); t.h(0); s = {t.mz(0) for _ in range(5)}; assert len(s) == 1
    print("selftest PASS", n); return 0


if __name__ == "__main__":
    sys.exit(main())
