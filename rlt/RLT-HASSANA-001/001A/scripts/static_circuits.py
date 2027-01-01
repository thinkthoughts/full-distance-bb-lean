"""RLT-HASSANA-001A static text readers. Counting and comparison of released text only:
no fault propagation, sampling, simulation or theorem checking takes place here."""
import collections
import hashlib
import json
import re

ALTERNATIVES = {"X_ERROR": 1, "Y_ERROR": 1, "Z_ERROR": 1, "DEPOLARIZE1": 3, "DEPOLARIZE2": 15}
PAIRED = {"CX", "CZ", "DEPOLARIZE2"}
LINE = re.compile(r"([A-Z_0-9]+)(?:\(([^)]*)\))?((?: \S+)*)")


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def stim_lines(path):
    raw = open(path, "rb").read()
    text = raw.decode("ascii")
    lines = text.split("\n")
    if lines[-1] == "":
        lines.pop()
    out = []
    for n, line in enumerate(lines):
        m = LINE.fullmatch(line)
        if not m:
            raise ValueError(f"{path}:{n + 1}: outside the accepted text grammar: {line[:60]!r}")
        out.append((m[1], m[2], m[3].split()))
    return raw, out


def memory_counts(path):
    """Static counts of a flat (REPEAT-free) BB memory circuit file."""
    raw, rows = stim_lines(path)
    targets, channels = collections.Counter(), collections.Counter()
    qubits, probabilities, observables, records, ticks = set(), set(), set(), 0, 0
    for name, arg, t in rows:
        if name == "TICK":
            ticks += 1
        elif name in ("DETECTOR", "OBSERVABLE_INCLUDE"):
            for x in t:
                k = int(re.fullmatch(r"rec\[-(\d+)\]", x)[1])
                if not 0 < k <= records:
                    raise ValueError("record reference out of range")
            targets[name] += 1
            if name == "OBSERVABLE_INCLUDE":
                observables.add(arg)
        else:
            q = [int(x) for x in t]
            qubits.update(q)
            n = len(q) // (2 if name in PAIRED else 1)
            targets[name] += n
            if name in ("M", "MX"):
                records += n
            if name in ALTERNATIVES:
                channels[name] += n
                probabilities.add(arg)
    return {
        "bytes": len(raw), "ends_with_newline": raw.endswith(b"\n"), "instruction_lines": len(rows),
        "instruction_names": sorted({r[0] for r in rows}), "qubits": len(qubits), "max_qubit_index": max(qubits),
        "tick_lines": ticks, "cnots": targets["CX"], "resets": targets["R"] + targets["RX"],
        "measurement_records": records, "detectors": targets["DETECTOR"], "observables": len(observables),
        "noise_locations": sum(channels.values()), "noise_locations_by_channel": dict(sorted(channels.items())),
        "physical_alternatives": sum(ALTERNATIVES[k] * v for k, v in channels.items()),
        "noise_arguments": sorted(probabilities),
    }


def failure_static(circuit, failure):
    """Checks that each listed fault names an existing channel, target group and allowed Pauli. Not a replay."""
    _, rows = stim_lines(circuit)
    f = json.load(open(failure))
    base, n = [], 0
    for name, _, t in rows:
        base.append(n)
        if name in ALTERNATIVES:
            n += len(t) // (2 if name in PAIRED else 1)
    pairs, ok = [], True
    for x in f["faults"]:
        name, _, t = rows[x["instruction_index"]]
        q, w = [int(v) for v in t], 2 if name in PAIRED else 1
        slots = {q.index(v) // w for _, v in x["paulis"]}
        allowed = {"X_ERROR": {"X"}, "Z_ERROR": {"Z"}}.get(name, {"X", "Y", "Z"})
        ok &= name == x["instruction"] and len(slots) == 1 and {p for p, _ in x["paulis"]} <= allowed
        code = 0
        for p, v in x["paulis"]:
            code |= {"X": 1, "Z": 2, "Y": 3}[p] << (2 * (q.index(v) % w))
        pairs.append([base[x["instruction_index"]] + slots.pop(), code])
    return {
        "declared_circuit_sha256_matches_bytes": f["circuit_sha256"] == sha256(circuit),
        "declared_fault_count": f["fault_count"], "listed_faults": len(f["faults"]),
        "distinct_locations": len({p[0] for p in pairs}), "each_fault_names_an_allowed_alternative": ok,
        "location_pauli_pairs": sorted(pairs),
        "publisher_reported_fired_detectors": f["fired_detectors"],
        "publisher_reported_flipped_observables": f["flipped_observables"],
    }


def cultivation(root):
    """Static comparison of circuit.json, circuit.qasm and circuit_s_proxy.stim."""
    d = json.load(open(f"{root}/circuit.json"))
    js = [(k, "M" if o["gate"] == "MZ" else o["gate"], tuple(o["targets"]), tuple(o.get("records", ())))
          for k, layer in enumerate(d["layers"]) for o in layer]
    lines = open(f"{root}/circuit.qasm").read().split("\n")
    qs, acc, layer, rec, i = [], {}, -1, 0, 0
    while i < len(lines):
        s = lines[i]
        if m := re.fullmatch(r"// layer (\d+)", s):
            layer = int(m[1])
        elif m := re.fullmatch(r"reset q\[(\d+)\];", s):
            x = lines[i + 1] == f"h q[{m[1]}];"
            qs.append((layer, "RX" if x else "R", (int(m[1]),), ()))
            i += x
        elif m := re.fullmatch(r"h q\[(\d+)\];", s):
            if lines[i + 1] != f"c[{rec}] = measure q[{m[1]}];" or lines[i + 2] != s:
                raise ValueError("unrecognised H context")
            qs.append((layer, "MX", (int(m[1]),), ()))
            rec, i = rec + 1, i + 2
        elif m := re.fullmatch(r"c\[(\d+)\] = measure q\[(\d+)\];", s):
            if int(m[1]) != rec:
                raise ValueError("record order")
            qs.append((layer, "M", (int(m[2]),), ()))
            rec += 1
        elif m := re.fullmatch(r"cx q\[(\d+)\], q\[(\d+)\];", s):
            qs.append((layer, "CX", (int(m[1]), int(m[2])), ()))
        elif m := re.fullmatch(r"(t|tdg) q\[(\d+)\];", s):
            qs.append((layer, {"t": "T", "tdg": "T_DAG"}[m[1]], (int(m[2]),), ()))
        elif m := re.fullmatch(r"if \(bool\((c\[\d+\](?: \^ c\[\d+\])*)\)\) ([xz]) q\[(\d+)\];", s):
            qs.append((layer, "COND_" + m[2].upper(), (int(m[3]),), tuple(map(int, re.findall(r"\d+", m[1])))))
        elif m := re.fullmatch(r"a\[(\d+)\] = (c\[\d+\](?: \^ c\[\d+\])*);", s):
            acc[int(m[1])] = tuple(map(int, re.findall(r"\d+", m[2])))
        elif not (s in ("", "barrier q;", "OPENQASM 3.0;", 'include "stdgates.inc";')
                  or s.startswith("// ") or re.fullmatch(r"(qubit|bit)\[\d+\] [qca];", s)):
            raise ValueError(f"unrecognised QASM line {s[:80]!r}")
        i += 1
    _, rows = stim_lines(f"{root}/circuit_s_proxy.stim")
    px, ff, dets, rec, layer, dep1, noise = [], [], [], 0, 0, 0, collections.Counter()
    for name, arg, t in rows:
        if name == "TICK":
            layer += 1
        elif name == "CX" and "rec" in t[0] or name == "CZ":
            ff.append((layer, "COND_X" if name == "CX" else "COND_Z", (int(t[1]),),
                       tuple(sorted(rec + int(x[4:-1]) for x in t[::2]))))
        elif name == "CX":
            px += [(layer, "CX", (int(t[k]), int(t[k + 1]))) for k in range(0, len(t), 2)]
        elif name in ("R", "RX", "M", "MX", "S", "S_DAG"):
            px += [(layer, {"S": "T", "S_DAG": "T_DAG"}.get(name, name), (int(x),)) for x in t]
            rec += len(t) if name in ("M", "MX") else 0
        elif name == "DETECTOR" and arg.split(",")[0] == "0":
            dets.append(tuple(sorted(rec + int(x[4:-1]) for x in t)))
        if name in ALTERNATIVES:
            noise[name] += len(t) // (2 if name in PAIRED else 1)
    plain = sorted((a, b, c) for a, b, c, _ in js if not b.startswith("COND"))
    cond = sorted((a, b, c, tuple(sorted(r))) for a, b, c, r in js if b.startswith("COND"))
    g = collections.Counter(x[1] for x in js)
    meas = g["M"] + g["MX"]
    resets = g["R"] + g["RX"]
    t_gates = g["T"] + g["T_DAG"]
    conds = g["COND_X"] + g["COND_Z"]
    idle = noise["DEPOLARIZE1"] - t_gates - meas - conds
    other = resets + t_gates + conds + idle
    xy = d["coords"]
    return {
        "qubits": d["n"], "layers": len(d["layers"]), "operations": len(js), "gates": dict(sorted(g.items())),
        "measurement_records": meas, "acceptance_checks": len(d["detectors"]),
        "acceptance_constants_nonzero": sum(bool(x.get("constant", 0)) for x in d["detectors"]),
        "cnots_off_nearest_neighbour": sum(
            abs(xy[str(c[0])][0] - xy[str(c[1])][0]) + abs(xy[str(c[0])][1] - xy[str(c[1])][1]) != 1
            for _, b, c, _ in js if b == "CX"),
        "qasm_operation_sequence_equals_json": js == qs,
        "qasm_acceptance_equals_json": [tuple(x["records"]) for x in d["detectors"]] == [acc[k] for k in sorted(acc)],
        "s_proxy_unconditional_operations_equal_json_per_layer_with_S_for_T": sorted(px) == plain,
        "s_proxy_feed_forward_equals_json": sorted(ff) == cond,
        "s_proxy_acceptance_sets_equal_json": sorted(dets) == sorted(tuple(sorted(x["records"])) for x in d["detectors"]),
        "idle_slots_read_from_s_proxy": idle,
        "fault_locations": len(js) + idle,
        "alternatives_manuscript_alphabet": 3 * other + 15 * g["CX"] + 7 * meas,
        "alternatives_dataset_card_alphabet": resets + 3 * (other - resets) + 15 * g["CX"] + 7 * meas,
        "alphabet_note": "Manuscript Appendix I assigns three Paulis to all 4,266 single-qubit locations, resets included; "
                         "the dataset card and S proxy assign one flip to each of the 191 resets.",
    }
