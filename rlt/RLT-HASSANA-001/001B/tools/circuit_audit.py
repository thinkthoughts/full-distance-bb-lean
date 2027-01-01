#!/usr/bin/env python3
"""RLT-HASSANA-001B-2 driver. usage: circuit_audit.py SUBJECT HF_DIR REPO OUT_DIR [--stim] [--controls]
SUBJECT is gross-X, gross-Z, two_gross-X or two_gross-Z. Expectations come from EXPECTED.json, frozen beforehand."""
import hashlib
import json
import os
import re
import resource
import sys
import time

import numpy as np
from rltcirc import ALLOWED, CHANNEL, Circuit, Refused, backward, effect, forward, judge, legal, sample

HERE = os.path.dirname(os.path.abspath(__file__))
EXPECTED = json.load(open(f"{HERE}/EXPECTED.json"))
sha = lambda b: hashlib.sha256(b).hexdigest()
NAME = {v: k for k, v in CHANNEL.items()}


def bits(v):
    out = []
    while v:
        b = v & -v
        out.append(b.bit_length() - 1)
        v ^= b
    return out


def placement(c):
    """C8. Each layer: reset->flip, flip->readout, CX->DEPOLARIZE2, one operation per qubit, and one DEPOLARIZE1 on
    exactly the idle allocated qubits (prepared in an earlier layer and not yet read out)."""
    bad, alive, layer, n = [], set(), [], 0
    def close():
        nonlocal alive
        ev = {}
        for o in layer:
            for q, tag in o:
                ev.setdefault(q, []).append(tag)
        start, now, used = set(alive), set(alive), set()
        for q, t in ev.items():
            s = tuple(t)
            if s in (("R", "X"), ("RX", "Z")):
                if q in start:
                    bad.append([n, q, "reset of a live qubit"])
                now.add(q)
            elif s in (("X", "M"), ("Z", "MX")):
                if q not in start:
                    bad.append([n, q, "readout of an unallocated qubit"])
                now.discard(q)
            elif len(s) == 2 and s[0][0] == "CX" and s[1][0] == "D2" and s[0][1:] == s[1][1:]:
                if q not in start:
                    bad.append([n, q, "CX on an unallocated qubit"])
            elif s == ("D1",):
                if q not in start:
                    bad.append([n, q, "idle noise on an unallocated qubit"])
                continue
            else:
                bad.append([n, q, "event sequence " + str(s)])
            used.add(q)
        for q in start - set(ev):
            bad.append([n, q, "idle allocated qubit without noise"])
        alive = now
    for o in c.ops:
        k = o[0]
        if k == "TICK":
            close()
            layer, n = [], n + 1
        elif k == "CX":
            layer.append([(q, ("CX", a, b)) for a, b in o[1] for q in (a, b)])
        elif k == "NOISE":
            for l in range(o[1], o[2]):
                kind, a, b, _ = c.loc[l]
                layer.append([(a, ("D2", a, b)), (b, ("D2", a, b))] if kind == 3 else [(a, ("X", "Z", "D1")[kind])])
        elif k in ("R", "RX", "M", "MX"):
            layer.append([(q, k) for q in o[1]])
    if layer:
        close()
        n += 1
    return {"layers": n, "violations": len(bad), "first": bad[:10], "allocated_at_end": len(alive)}


def columns(c, gen):
    """Complete effect map. Returns distinct nonzero effects with digests over the sorted columns and the whole map."""
    table, zero, undetected, per = {}, 0, 0, []
    full = (1 << c.ndet) - 1
    for l, (k, *_) in enumerate(c.loc):
        row = []
        for p in ALLOWED[k]:
            e = effect(gen[l], p)
            if e:
                table[e] = table.get(e, 0) + 1
                undetected += not e & full
            else:
                zero += 1
            row.append((p, e))
        per.append(row)
    text = {e: " ".join(f"D{b}" if b < c.ndet else f"L{b - c.ndet}" for b in bits(e)) for e in table}
    order = sorted(text.values())
    h = hashlib.sha256("".join(t + "\n" for t in order).encode()).hexdigest()
    index = {t: i for i, t in enumerate(order)}
    m = hashlib.sha256()
    for l, row in enumerate(per):
        for p, e in row:
            m.update(f"{l} {p} {index[text[e]] if e else '-'}\n".encode())
    syndromes = {e & full for e in table}
    return table, {"alternatives": sum(map(len, per)), "zero_effect_alternatives": zero, "nonzero_alternatives": sum(table.values()),
                   "distinct_nonzero_columns": len(table), "columns_sha256": h, "alternative_to_column_map_sha256": m.hexdigest(),
                   "single_faults_flipping_a_logical_silently": undetected,
                   "distinct_syndromes": len(syndromes),
                   "pairs_of_columns_with_equal_syndrome": len(table) - len(syndromes),
                   "max_detectors_in_a_column": max((e & full).bit_count() for e in table)}


def dataset_faults(c, path):
    f, out = json.load(open(path)), []
    first = {o[-1]: o[1] for o in c.ops if o[0] == "NOISE"}
    for x in f["faults"]:
        n = x["instruction_index"]
        name = c.lines[n].split("(")[0]
        if name != x["instruction"]:
            raise Refused("instruction name mismatch")
        slot = {}
        for l in range(first[n], first[n] + len(c.lines[n].split(")")[1].split()) // (2 if name == "DEPOLARIZE2" else 1)):
            _, a, b, _ = c.loc[l]
            slot[a] = (l, 0)
            if name == "DEPOLARIZE2":
                slot[b] = (l, 2)
        ls = {slot[q][0] for _, q in x["paulis"]}
        if len(ls) != 1:
            raise Refused("one fault spans several locations")
        out.append((ls.pop(), sum({"X": 1, "Z": 2, "Y": 3}[p] << slot[q][1] for p, q in x["paulis"])))
    return out, f


def gf2_rank(rows):
    piv = {}
    for v in rows:
        while v:
            h = v.bit_length()
            if h not in piv:
                piv[h] = v
                break
            v ^= piv[h]
    return len(piv)


def code_check(c, spec, basis):
    """C12: final readout, observables and final detectors against the published polynomials."""
    l, m, n = spec["l"], spec["m"], 2 * spec["l"] * spec["m"]
    last = next(o for o in reversed(c.ops) if o[0] in ("M", "MX"))
    start = next(o for o in c.ops if o[0] in ("R", "RX"))
    want = ("MX", "RX") if basis == "X" else ("M", "R")
    at = {o[2] + i: q for o in [last] for i, q in enumerate(o[1])}
    final = {r for r in at}
    obs = [sum(1 << at[r] for r in o[2] if r in at) for o in c.ops if o[0] == "OBS"]
    only_final = all(r in final for o in c.ops if o[0] == "OBS" for r in o[2])
    data_only = all(at[r] < n for o in c.ops if o[0] == "OBS" for r in o[2] if r in at)
    fin = [sum(1 << at[r] for r in o[2] if r in at and at[r] < n) for o in c.ops if o[0] == "DET"]
    fin = [v for v in fin if v]
    res = {"data_prepared_and_read_in_memory_basis": [last[0], start[0]] == list(want) and set(range(n)) <= set(start[1]) and set(range(n)) <= set(last[1]),
           "observables_use_only_final_data_readout": only_final and data_only, "conventions": {}}
    for name, s in (("plus", 1), ("minus", -1)):
        def poly(terms, i, j, sign):
            v = 0
            for a, b in terms:
                v ^= 1 << (((i + sign * a) % l) * m + (j + sign * b) % m)
            return v
        idx = [(i, j) for i in range(l) for j in range(m)]
        half = l * m
        hx = [poly(spec["A"], i, j, s) | poly(spec["B"], i, j, s) << half for i, j in idx]
        hz = [poly(spec["B"], i, j, -s) | poly(spec["A"], i, j, -s) << half for i, j in idx]
        same, other = (hx, hz) if basis == "X" else (hz, hx)
        rs, ro = gf2_rank(same), gf2_rank(other)
        res["conventions"][name] = {
            "checks_commute": all((a & b).bit_count() % 2 == 0 for a in hx for b in hz), "k": n - rs - ro,
            "observables_commute_with_opposite_checks": all((v & h).bit_count() % 2 == 0 for v in obs for h in other),
            "observables_independent_modulo_checks": gf2_rank(same + obs) - rs,
            "final_detector_data_parts": len(fin), "final_detector_parts_in_check_space": gf2_rank(same + fin) == rs,
            "final_detector_parts_rank": gf2_rank(fin), "check_rank": rs}
    res["verdict"] = "PASS" if res["data_prepared_and_read_in_memory_basis"] and res["observables_use_only_final_data_readout"] and any(
        v["checks_commute"] and v["k"] == 12 and v["observables_commute_with_opposite_checks"] and v["observables_independent_modulo_checks"] == 12
        and v["final_detector_parts_in_check_space"] and v["final_detector_parts_rank"] == v["check_rank"] for v in res["conventions"].values()) else "FAIL"
    return res


def mutate(lines, what):
    L = list(lines)
    first = lambda p, k=0: [i for i, s in enumerate(L) if s.startswith(p)][k]
    if what == "N1":
        i = first("DEPOLARIZE2(")
        L[i] = L[i].replace("0.001", "0.002", 1)
    elif what == "N3":
        i = first("CX ")
        t = L[i].split()
        t[1], t[2] = t[2], t[1]
        L[i] = " ".join(t)
    elif what == "N4":
        i = next(i for i, s in enumerate(L) if s.startswith("DETECTOR") and s.count("rec[") >= 2)
        L[i] = L[i].rsplit(" rec[", 1)[0]
    elif what == "N5":
        i = first("DEPOLARIZE2(")
        t = L[i].split()
        L[i] = " ".join(t[:1] + t[3:])
    elif what == "N18":
        # Same record block, so that exchanging the two lines keeps every relative reference valid.
        i = next(i for i in range(len(L) - 1) if L[i].startswith("DETECTOR") and L[i + 1].startswith("DETECTOR"))
        L[i], L[i + 1] = L[i + 1], L[i]
    elif what == "P1":
        i = next(i for i, s in enumerate(L) if s.startswith("CX ") and len(s.split()) >= 5)
        t = L[i].split()
        L[i] = " ".join([t[0], *t[3:5], *t[1:3], *t[5:]])
    return "\n".join(L).encode()


def main():
    subject, hf, repo, out = sys.argv[1:5]
    fam, basis = subject.split("-")
    ex = EXPECTED[fam]
    path = f"{hf}/{ex['folder']}/{basis}.stim"
    data, t0 = open(path, "rb").read(), time.time()
    R = {"subject": subject, "circuit_sha256": sha(data), "obligations": {}, "controls": {}, "timings_s": {}}
    tick = lambda k: R["timings_s"].__setitem__(k, round(time.time() - t0, 1))
    ob = R["obligations"]
    put = lambda k, ok, **d: ob.__setitem__(k, {"status": "PASS" if ok else "FAIL", **d})
    put("A0 bytes", R["circuit_sha256"] == ex["sha256"][basis])
    if ob["A0 bytes"]["status"] != "PASS":
        raise SystemExit("circuit bytes differ from the registered subject")
    c = Circuit(data)
    put("A1 parse and census", [c.nq, c.ndet, c.nobs, c.nrec, len(c.loc), c.alternatives()] == ex["census"],
        observed=[c.nq, c.ndet, c.nobs, c.nrec, len(c.loc), c.alternatives()], order="qubits, detectors, observables, records, locations, alternatives")
    p = placement(c)
    put("A2 noise placement (C8)", p["violations"] == 0 and p["layers"] == ex["layers"], **p)
    tick("parsed")
    gen, problems = backward(c)
    put("A3 noiseless outputs deterministic and zero (C10)", not problems, violations=len(problems), first=problems[:5])
    tick("backward")
    fw = forward(c)
    put("A4 backward equals forward for every generator", fw == gen, generators=4 * len(gen))
    del fw
    tick("forward")
    table, col = columns(c, gen)
    put("E complete column effects derived (RLT side)", col["alternatives"] == c.alternatives(), **col)
    ob["E-cmp column-by-column comparison with the Lean table"] = {"status": "BLOCKED", "why": "RawX/RawZ and grossX/grossZ model data are withheld"}
    put("N aggregate column count", col["distinct_nonzero_columns"] == ex["columns"][basis], observed=col["distinct_nonzero_columns"],
        publisher=ex["columns"][basis], scope="equality of two integers; supports no claim about individual columns")
    put("E5 no silent logical of cost 1 or 2", col["single_faults_flipping_a_logical_silently"] == 0 and col["pairs_of_columns_with_equal_syndrome"] == 0)
    tick("columns")
    d, W, rng = ex["distance"], {}, np.random.default_rng(1001)
    fs, doc = dataset_faults(c, f"{hf}/{ex['folder']}/{basis}_failure.json")
    W["dataset failure file"] = fs
    if fam == "gross":
        W["Lean Full%sBase literal" % basis] = [(int(a), int(b)) for a, b in re.findall(
            r"⟨(\d+),(\d+)⟩", open(f"{repo}/gross/PauliBridge/Full{basis}Base.lean").read())]
    else:
        ob["W Lean witness literal (column indices)"] = {"status": "BLOCKED", "why": "index-to-column table is withheld"}
    full = (1 << c.ndet) - 1
    for name, f in W.items():
        e = 0
        for l, q in f:
            e ^= effect(gen[l], q)
        runs = [sample(c, f, rng) for _ in range(ex["samples"])]
        obs = bits(e >> c.ndet)
        quiet = all(not a and sorted(b) == obs for a, b in runs)
        put("W legal physical witness: " + name, judge(c, gen, f, d) == "witness" and quiet, verdict=judge(c, gen, f, d), cost=len(f),
            fired_detectors=bits(e & full), flipped_observables=obs, sampled_state_branches=len(runs), branches_agree=quiet,
            kinds=sorted(NAME[c.loc[l][0]] for l, _ in f),
            **({"publisher_observables_match": obs == doc["flipped_observables"]} if name.startswith("dataset") else {}))
    a, b = sample(c, [], rng)
    put("A5 noiseless sampled branch is silent", not a and not b)
    tick("witnesses")
    cc = code_check(c, ex["code"], basis)
    ob["A6 code, observables and final checks (C12)"] = {"status": cc.pop("verdict"), **cc}
    if "--stim" in sys.argv:
        import stim
        dem = stim.Circuit(data.decode()).detector_error_model(decompose_errors=False, flatten_loops=True)
        s = set()
        for i in dem:
            if i.type == "error":
                v = 0
                for t in i.targets_copy():
                    v ^= 1 << (t.val + (c.ndet if t.is_logical_observable_id() else 0))
                s.add(v)
        ob["S diagnostic: Stim column set equals RLT column set"] = {"status": "PASS" if s == set(table) else "FAIL", "stim": stim.__version__,
            "stim_columns": len(s), "only_stim": len(s - set(table)), "only_rlt": len(set(table) - s)}
        tick("stim")
    # ---- controls on the witness judge, every subject
    k = R["controls"]
    con = lambda i, ok, **x: k.__setitem__(i, {"outcome": "AS_EXPECTED" if ok else "UNEXPECTED", **x})
    for name, f in W.items():
        v = [judge(c, gen, f[:i] + f[i + 1:], d - 1) for i in range(len(f))]
        con(f"N7 {name}", "witness" not in v, verdicts=sorted(set(v)))
    two = next(((l, q) for l, q in fs if c.loc[l][0] == 3 and q & 3 and q >> 2), None)
    l0 = next(l for l in range(len(c.loc)) if c.loc[l][0] == 3)
    l1, q1 = two or (l0, 5)
    split = [x for x in fs if x[0] != l1] + [(l1, q1 & 3), (l1, q1 & 12)]
    con("N6", judge(c, gen, split, len(split)) == "repeated location", source="dataset fault" if two else "constructed")
    lx = next(l for l in range(len(c.loc)) if c.loc[l][0] == 0)
    con("N16", judge(c, gen, [(lx, 2)], 1) == "Pauli outside the channel")
    other = json.load(open(f"{hf}/{ex['folder']}/{'Z' if basis == 'X' else 'X'}_failure.json"))
    con("N17", other["circuit_sha256"] != R["circuit_sha256"], rule="a failure file binds to one circuit hash")
    con("N1", sha(mutate(c.lines, "N1")) != ex["sha256"][basis], rule="refused at the hash boundary")
    if "--controls" in sys.argv:
        for i in ("N3", "N4", "N5", "N18", "P1"):
            m = mutate(c.lines, i)
            try:
                c2 = Circuit(m)
            except Refused as err:
                con(i, i != "P1", refused=str(err))
                continue
            g2, pr = backward(c2)
            pl, (_, k2) = placement(c2), columns(c2, g2)
            same, count = k2["columns_sha256"] == col["columns_sha256"], k2["distinct_nonzero_columns"] == col["distinct_nonzero_columns"]
            seen = {"random_outputs": len(pr), "placement_violations": pl["violations"], "columns_equal": same, "count_equal": count, "bytes_equal": m == data}
            con(i, {"N3": bool(pr) or not same, "N4": bool(pr) or not same, "N5": pl["violations"] > 0 and len(c2.loc) == len(c.loc) - 1,
                    "N18": count and not same and not pr, "P1": same and not pr and m != data}[i], **seen)
        if fam == "gross":
            con("P2", all(ob[x]["status"] == "PASS" for x in ob if x.startswith("W legal")) and len({tuple(sorted(f)) for f in W.values()}) == 2)
    tick("done")
    R["peak_rss_mib"] = round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, 1)
    os.makedirs(out, exist_ok=True)
    json.dump(R, open(f"{out}/{subject}.json", "w"), indent=1)
    for x, v in ob.items():
        print(v["status"], x)
    for x, v in k.items():
        print(v["outcome"], "control", x)
    print(R["timings_s"], R["peak_rss_mib"])


if __name__ == "__main__":
    main()
