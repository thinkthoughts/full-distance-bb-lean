#!/usr/bin/env python3
"""Post-freeze supplementary checks for RLT-HASSANA-001B. They change no registered verdict.
usage: supplementary.py placement HF_DIR OUT | library SUBJECT TOOLS PACKAGES WORK OUT"""
import json
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)


def placement(hf, out):
    from rltcirc import ALLOWED, Circuit, backward, effect
    R, E = {}, json.load(open(f"{HERE}/EXPECTED.json"))
    for fam, ex in E.items():
        for b in "XZ":
            c = Circuit(open(f"{hf}/{ex['folder']}/{b}.stim", "rb").read())
            gen, _ = backward(c)
            layers, cur = [], {}
            for o in c.ops:
                if o[0] == "TICK":
                    layers.append(cur)
                    cur = {}
                elif o[0] == "CX":
                    for p in o[1]:
                        for q in p:
                            cur.setdefault(q, []).append("CX")
                elif o[0] == "NOISE":
                    for l in range(o[1], o[2]):
                        if c.loc[l][0] == 2:
                            cur.setdefault(c.loc[l][1], []).append(l)
                elif o[0] in ("R", "RX", "M", "MX"):
                    for q in o[1]:
                        cur.setdefault(q, []).append(o[0][0])
            tail = bool(cur)
            if tail:
                layers.append(cur)
            alive, n = set(), dict(idle_allocated_with_noise=0, idle_allocated_without_noise=0, idle_unallocated_with_noise=0,
                                   idle_unallocated_without_noise=0, alternatives_at_unallocated_idle=0, of_those_with_zero_effect=0)
            for L in layers:
                start = set(alive)
                for q in range(c.nq):
                    t = L.get(q, [])
                    noise = [x for x in t if isinstance(x, int)]
                    if "R" in t:
                        alive.add(q)
                    elif "M" in t:
                        alive.discard(q)
                    elif "CX" not in t:
                        n[f"idle_{'' if q in start else 'un'}allocated_with{'' if noise else 'out'}_noise"] += 1
                        if noise and q not in start:
                            for p in ALLOWED[2]:
                                n["alternatives_at_unallocated_idle"] += 1
                                n["of_those_with_zero_effect"] += not effect(gen[noise[0]], p)
            R[f"{fam}-{b}"] = {"tick_lines": sum(o[0] == "TICK" for o in c.ops), "layers_by_C8": len(layers), "operations_after_last_tick": tail, **n}
    json.dump(R, open(f"{out}/supplementary-placement.json", "w"), indent=1)
    print(json.dumps(R, indent=1))


def library(subject, tools, packages, work, out):
    """Every theorem named in the frozen Lean axiom audit, exported per package and replayed in both checkers."""
    import subprocess
    import export_audit as A
    deps = [f"{packages}/{p}/.lake/build/lib/lean" for p in sorted(os.listdir(packages))]
    R = {}
    ref = A.Export(f"{work}/reference.ndjson")
    for pkg in ("gross", "two_gross"):
        rows = [json.loads(x) for x in open(f"{work}/axioms-{pkg}.jsonl")]
        names = [x["name"] for x in rows if x["kind"] == "theorem"]
        mods = sorted({x["module"] for x in rows})
        env = {"PATH": f"{tools}/lean/bin:/usr/bin:/bin", "HOME": "/nonexistent", "LEAN_PATH": ":".join([f"{work}/../build-{pkg}/lib", *deps]),
               **{k: v for k, v in os.environ.items() if k.startswith("RLT_")}}
        tag, run = f"LIB-{pkg}", {}
        def m(key, cmd, so):
            with open(so, "w") as o, open(f"{work}/{tag}.{key}.err", "w") as e:
                subprocess.run([sys.executable, f"{HERE}/measure.py", f"{work}/{tag}.{key}.res.json", *cmd], stdout=o, stderr=e, env=env, cwd=work)
            r = json.load(open(f"{work}/{tag}.{key}.res.json"))
            r.pop("command")
            r["stderr_tail"] = open(f"{work}/{tag}.{key}.err").read()[-300:]
            run[key] = r
            return r
        p = f"{work}/{tag}.ndjson"
        m("export", [f"{tools}/lean4export-310/.lake/build/bin/lean4export", *mods, "--", *names], p)
        if run["export"]["exit"] != 0:
            R[pkg] = {"status": "BLOCKED", "runs": run}
            continue
        x = A.Export(p)
        m("oxilean", [f"{tools}/oxi/oxilean-verify", "--quiet", "--no-color", "--limits", "corpus", "--json", f"{work}/{tag}.oxilean.json", "--json-full", p], f"{work}/{tag}.oxilean.out")
        json.dump({"export_file_path": p, "use_stdin": False, "permitted_axioms": None, "unpermitted_axiom_hard_error": False, "unsafe_permit_all_axioms": True,
                   "nat_extension": True, "string_extension": True, "num_threads": 1, "stack_size_bytes": 1 << 30}, open(f"{work}/{tag}.cfg", "w"))
        m("nanoda", [f"{tools}/nanoda/rlt-oxi-nanoda-perdecl", f"{work}/{tag}.cfg"], f"{work}/{tag}.nanoda.jsonl")
        verdicts = {}
        for k, f in (("oxilean", f"{work}/{tag}.oxilean.json"), ("nanoda", f"{work}/{tag}.nanoda.jsonl")):
            e = A.engine_rows(f, k)
            v = [A.judge(x, n, e, k, run[k]) for n in names]
            verdicts[k] = {"targets": {s: sum(y["verdict"] == s for y in v) for s in sorted({y["verdict"] for y in v})},
                           "not_pass": [[n, y] for n, y in zip(names, v) if y["verdict"] != "PASS"][:30]}
        ax = {n: x.axioms(n) for n in names if n in x.decl}
        R[pkg] = {"theorems": len(names), "export_bytes": os.path.getsize(p), "declarations": len(x.decl), "duplicates": x.duplicates, "runs": run, "verdicts": verdicts,
                  "axioms_seen": sorted({a for v in ax.values() for a in v}),
                  "axiom_identities_equal_reference": all(x.decl[a]["hash"] == ref.decl[a]["hash"] and x.statement_digest(a) == ref.statement_digest(a) for a in {a for v in ax.values() for a in v}),
                  "dependency_completeness": "NOT_ASSESSED"}
    json.dump(R, open(f"{out}/supplementary-library.json", "w"), indent=1)
    print(json.dumps(R, indent=1)[:5000])


{"placement": placement, "library": library}[sys.argv[1]](*map(os.path.abspath, sys.argv[2:]))
