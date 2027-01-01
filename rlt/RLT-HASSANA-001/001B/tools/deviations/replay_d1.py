#!/usr/bin/env python3
"""RLT-HASSANA-001B-1 driver, run after lean_build.py for both packages.
usage: replay.py SUBJECT TOOLS PACKAGES_DIR WORK OUT    (TOOLS holds lean/, lean4export-310/, oxi/, nanoda/)"""
import glob
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import export_audit as A  # noqa: E402

subject, tools, packages, work, out = map(os.path.abspath, sys.argv[1:6])
here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T = json.load(open(f"{here}/TARGETS.json"))
os.makedirs(work, exist_ok=True)
os.makedirs(out, exist_ok=True)
deps = [f"{packages}/{p}/.lake/build/lib/lean" for p in sorted(os.listdir(packages))]
EXE = {"oxilean": f"{tools}/oxi/oxilean-verify", "nanoda": f"{tools}/nanoda/rlt-oxi-nanoda-perdecl",
       "lean4export": f"{tools}/lean4export-310/.lake/build/bin/lean4export", "lean": f"{tools}/lean/bin/lean"}


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def env(*libs):
    return {"PATH": f"{tools}/lean/bin:/usr/bin:/bin", "HOME": "/nonexistent", "LEAN_PATH": ":".join([*libs, *deps]),
            **{k: v for k, v in os.environ.items() if k.startswith("RLT_")}}


def measured(tag, cmd, stdout, e):
    with open(stdout, "w") as o, open(f"{work}/{tag}.err", "w") as err:
        subprocess.run([sys.executable, f"{here}/measure.py", f"{work}/{tag}.res.json", *cmd], stdout=o, stderr=err, env=e, cwd=work)
    r = json.load(open(f"{work}/{tag}.res.json"))
    r["stderr_tail"] = open(f"{work}/{tag}.err").read()[-400:]
    return r


def export(tag, mods, names, libs):
    p = f"{work}/{tag}.ndjson"
    r = measured(f"{tag}.export", [EXE["lean4export"], *mods, "--", *names], p, env(*libs))
    return p, {**r, "sha256": sha(p), "bytes": os.path.getsize(p)}


def engines(tag, p):
    """Both engines on one export. OxiLean: corpus preset. Nanoda: every axiom admitted, axiom policy applied here."""
    res = {}
    o = f"{work}/{tag}.oxilean.json"
    if os.path.exists(o):
        os.remove(o)
    res["oxilean"] = (measured(f"{tag}.oxilean", [EXE["oxilean"], "--quiet", "--no-color", "--limits", "corpus", "--json", o, "--json-full", p],
                               f"{work}/{tag}.oxilean.out", env()), o)
    cfg = f"{work}/{tag}.nanoda.cfg"
    json.dump({"export_file_path": p, "use_stdin": False, "permitted_axioms": None, "unpermitted_axiom_hard_error": False,
               "unsafe_permit_all_axioms": True, "nat_extension": True, "string_extension": True, "num_threads": 1,
               "stack_size_bytes": 1 << 30}, open(cfg, "w"))
    n = f"{work}/{tag}.nanoda.jsonl"
    res["nanoda"] = (measured(f"{tag}.nanoda", [EXE["nanoda"], cfg], n, env()), n)
    return {k: (r, A.engine_rows(f, k), f) for k, (r, f) in res.items()}


R = {"executables": {k: sha(v) for k, v in EXE.items()}, "obligations": {}, "groups": {}, "controls": {}}
ob, con = R["obligations"], lambda i, ok, **x: R["controls"].__setitem__(i, {"outcome": "AS_EXPECTED" if ok else "UNEXPECTED", **x})
libs = {p: f"{work}/../build-{p}/lib" for p in ("gross", "two_gross")}
build = {p: json.load(open(f"{work}/../build-{p}/build.json"))["modules"] for p in libs}
for p, rows in build.items():
    st = {r["status"] for r in rows}
    ob[f"L1 build {p}"] = {"status": "PASS" if st == {"PASS"} else "FAIL" if "FAIL" in st else "BLOCKED", "modules": len(rows),
                           "not_pass": [r["module"] for r in rows if r["status"] != "PASS"], "sources_equal_receipts": sum(r["source_equals_receipt"] for r in rows),
                           "sorry_warnings": sum(r["log_has_sorry_warning"] for r in rows)}
    ob[f"L7 diagnostic: object digests equal publisher receipts, {p}"] = {"status": "RECORDED", "equal": sum(r["object_equals_receipt"] for r in rows), "of": len(rows)}

# L2: Lean's own axiom collection over every constant of every library module
for p in libs:
    f = f"{work}/axioms-{p}.jsonl"
    r = measured(f"axioms-{p}", [EXE["lean"], "--run", f"{here}/AxiomAudit.lean", *[m["module"] for m in build[p]]], f, env(libs[p]))
    rows = [json.loads(x) for x in open(f)] if r["exit"] == 0 else []
    th = [x for x in rows if x["kind"] == "theorem"]
    extra = [x["name"] for x in rows if set(x["axioms"]) - set(A.STANDARD)]
    ob[f"L2 axiom names {p}"] = {"status": "BLOCKED" if not rows else "PASS" if not [x for x in th if x["name"] in set(extra)] else "FAIL",
        "constants": len(rows), "theorems": len(th), "declared_axioms": [x["name"] for x in rows if x["kind"] == "axiom"],
        "constants_outside_standard_three": extra[:40], "theorems_by_axiom_set": {k: sum(",".join(sorted(x["axioms"])) == k for x in th)
                                                                                 for k in sorted({",".join(sorted(x["axioms"])) for x in th})},
        "flagged": {k: [x["name"] for x in rows if x[k]][:40] for k in ("unsafe", "partial", "implemented_by", "extern")}, "resources": r, "raw_sha256": sha(f)}

# L3 reference: the three axioms exported from the pinned toolchain's own library
p, r = export("reference", ["Init"], list(A.STANDARD), [])
ref = A.Export(p)
ident = lambda x, a: [x.decl[a]["hash"], x.statement_digest(a)]
REF = {a: ident(ref, a) for a in A.STANDARD}
R["axiom_reference"] = {"export": r, "identities": REF}

exports = {}
for g, t in T.items():
    p, r = export(g, t["modules"], t["theorems"], [libs[t["package"]]])
    G = R["groups"][g] = {"package": t["package"], "export": r, "theorems": {}}
    if r["exit"] != 0:
        for n in t["theorems"]:
            G["theorems"][n] = {"engines": {"oxilean": {"verdict": "INCOMPLETE"}, "nanoda": {"verdict": "INCOMPLETE"}}, "why": "export failed"}
        continue
    x, E = A.Export(p), engines(g, p)
    exports[g] = (p, x, E)
    G |= {"header": x.meta, "declarations": len(x.decl), "duplicate_declarations": x.duplicates,
          "engine_runs": {k: {**e[0], "rows": None if e[1] is None else sum(map(len, e[1].values())), "verdict_counts": None if e[1] is None else
                              {v: sum(y.count(v) for y in e[1].values()) for v in sorted({z for y in e[1].values() for z in y})}, "raw_sha256": sha(e[2]) if os.path.exists(e[2]) else None}
                          for k, e in E.items()}}
    for n in t["theorems"]:
        ax = x.axioms(n) if n in x.decl else None
        G["theorems"][n] = {
            "statement_digest": x.statement_digest(n) if n in x.decl else None, "axioms": ax,
            "axiom_names_permitted": ax is not None and set(ax) <= set(A.STANDARD),
            "axiom_identities_equal_reference": ax is not None and all(a in REF and ident(x, a) == REF[a] for a in ax),
            "dependency_completeness": "NOT_ASSESSED (RV-DEV-018; Lean 4.27.0-rc1 unregistered)",
            "engines": {k: A.judge(x, n, e[1], k, e[0]) for k, e in E.items()}}
every = [(g, n, v) for g, G in R["groups"].items() for n, v in G["theorems"].items()]
ob["L3 axiom identities"] = {"status": "PASS" if all(v.get("axiom_names_permitted") and v.get("axiom_identities_equal_reference") for *_, v in every) else "FAIL"}
for k in ("oxilean", "nanoda"):
    c = {}
    for *_, v in every:
        c[v["engines"][k]["verdict"]] = c.get(v["engines"][k]["verdict"], 0) + 1
    ob[f"{'L4' if k == 'oxilean' else 'L5'} {k} replay"] = {"status": "PASS" if set(c) == {"PASS"} else "FAIL" if "REJECTED" in c else "BLOCKED", "targets": c}

# ---- controls
ctl = f"{work}/ctl"
shutil.rmtree(ctl, ignore_errors=True)
os.makedirs(ctl)
for m in ("RLTCtl10", "RLTCtl11"):
    R["controls"][f"{m} compile"] = {"outcome": "RECORDED", "exit": measured(m, [EXE["lean"], "-R", f"{here}/controls", "-o", f"{ctl}/{m}.olean", f"{here}/controls/{m}.lean"], f"{work}/{m}.log", env(libs["gross"]))["exit"]}
n10 = "PauliBridge.Concrete.Linear.frame_exact_of_projected_export"
p, r = export("N10", ["RLTCtl10"], [n10], [ctl, libs["gross"]])
if r["exit"] == 0:
    x, E = A.Export(p), engines("N10", p)
    v = {k: A.judge(x, n10, e[1], k, e[0])["verdict"] for k, e in E.items()}
    want = R["groups"]["FRAME"]["theorems"][n10]["statement_digest"]
    con("N10", want is not None and x.statement_digest(n10) != want, engines=v, rule="statement digest differs from the registered theorem")
else:
    con("N10", False, why="export failed")
p, r = export("N11", ["RLTCtl11"], ["RLTCtl.uses"], [ctl])
x, E = A.Export(p), engines("N11", p)
con("N11a", x.axioms("RLTCtl.uses") == ["RLTCtl.propext"], axioms=x.axioms("RLTCtl.uses"), engines={k: A.judge(x, "RLTCtl.uses", e[1], k, e[0])["verdict"] for k, e in E.items()},
    rule="an axiom outside the three permitted names refuses the theorem, whatever the kernels say")
# N11b: genuine name, different statement, by editing the reference export
lines = open(f"{work}/reference.ndjson").read().splitlines()
i = next(i for i, s in enumerate(lines) if '"axiom"' in s and ref.decl["propext"] and json.loads(s).get("axiom", {}).get("levelParams") == [])
d = json.loads(lines[i])
d["axiom"]["type"] = next(json.loads(s)["ie"] for s in lines if '"sort":0' in s)
lines[i] = json.dumps(d)
open(f"{work}/N11b.ndjson", "w").write("\n".join(lines) + "\n")
y = A.Export(f"{work}/N11b.ndjson")
con("N11b", ident(y, "propext") != REF["propext"], rule="same axiom name, different statement: identity differs")
# N12: evidence must belong to the present source and object
m = build["gross"][0]
fresh = lambda src: sha(src) == m["source_sha256"]
stale = f"{work}/stale.lean"
shutil.copy(f"{subject}/gross/{m['module'].replace('.', '/')}.lean", stale)
ok = fresh(stale)
open(stale, "a").write("-- changed\n")
con("N12", ok and not fresh(stale), rule="a record is refused once its source digest differs")
# N13: the fault-model theorem offered for the physical claim
text = open(f"{subject}/two_gross/TwoGross512/Certified.lean").read()
con("N13", "ExactDistance RawX.model 18" in text and not re.search(r"SourceDistanceExactly|DistanceExactly|inputBytes", text),
    rule="H2 needs a statement about circuit bytes; H2-F has none")
# N19: a target's proof replaced by another theorem's proof
for g in ("FRAME", "CERT"):
    if g not in exports:
        con(f"N19 {g}", False, why="export unavailable")
        continue
    p = exports[g][0]
    names, th = {0: ""}, []
    with open(p) as f:
        L = f.read().splitlines()
    for i, s in enumerate(L):
        if s.startswith('{"in"') or '"str":{' in s and '"in":' in s:
            z = json.loads(s)
            q = z.get("str") or z.get("num")
            names[z["in"]] = (names[q["pre"]] + "." if q["pre"] else "") + str(q.get("str", q.get("i")))
        elif '"thm"' in s:
            th.append(i)
    a, b = T[g]["theorems"][:2]
    at = {names[json.loads(L[i])["thm"]["name"]]: i for i in th}
    da, db = json.loads(L[at[a]]), json.loads(L[at[b]])
    first, last = (a, b) if at[a] < at[b] else (b, a)          # the later one receives the earlier proof, so it is well scoped
    dl, df = json.loads(L[at[last]]), json.loads(L[at[first]])
    dl["thm"]["value"] = df["thm"]["value"]
    L[at[last]] = json.dumps(dl)
    q = f"{work}/N19-{g}.ndjson"
    open(q, "w").write("\n".join(L) + "\n")
    x, E = A.Export(q), engines(f"N19-{g}", q)
    v = {k: A.judge(x, last, e[1], k, e[0]) for k, e in E.items()}
    con(f"N19 {g}", all(w["verdict"] == "REJECTED" and w["local"] == "rejected" for w in v.values()), target=last, engines={k: [w["verdict"], w.get("local")] for k, w in v.items()})

json.dump(R, open(f"{out}/replay.json", "w"), indent=1, ensure_ascii=False)
for k, v in ob.items():
    print(v["status"], k, v.get("targets", ""))
for k, v in R["controls"].items():
    print(v["outcome"], "control", k)
