#!/usr/bin/env python3
"""Compile one package's publisher library list module by module, measured, and compare with publisher receipts.
usage: lean_build.py SUBJECT_PKG_DIR LEAN_BIN PACKAGES_DIR OUT_DIR"""
import hashlib
import json
import os
import re
import subprocess
import sys

pkg, lean, packages, out = map(os.path.abspath, sys.argv[1:5])
here = os.path.dirname(os.path.abspath(__file__))
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
mods = open(f"{pkg}/LIBRARY_MODULES.txt").read().split()
src = lambda m: f"{pkg}/{m.replace('.', '/')}.lean"
deps = {m: [x for x in re.findall(r"^import (\S+)", open(src(m)).read(), re.M) if x in mods] for m in mods}
order, seen = [], set()


def visit(m):
    if m not in seen:
        seen.add(m)
        [visit(d) for d in deps[m]]
        order.append(m)


[visit(m) for m in mods]
receipts = {}
for r in os.listdir(f"{pkg}/receipts"):
    for line in open(f"{pkg}/receipts/{r}"):
        x = json.loads(line)
        receipts[x["module"]] = x
lib = f"{out}/lib"
path = ":".join([lib] + [f"{packages}/{p}/.lake/build/lib/lean" for p in sorted(os.listdir(packages))])
env = {"PATH": "/usr/bin:/bin", "HOME": "/nonexistent", "LEAN_PATH": path, **{k: v for k, v in os.environ.items() if k.startswith("RLT_")}}
rows = []
for m in order:
    o = f"{lib}/{m.replace('.', '/')}.olean"
    os.makedirs(os.path.dirname(o), exist_ok=True)
    os.makedirs(f"{out}/logs", exist_ok=True)
    res = f"{out}/logs/{m}.res.json"
    with open(f"{out}/logs/{m}.log", "w") as log:
        subprocess.run([sys.executable, f"{here}/measure.py", res, lean, "-j1", "-s", "131072", "-o", o, os.path.relpath(src(m), pkg)],
                       cwd=pkg, env=env, stdout=log, stderr=subprocess.STDOUT)
    r, log = json.load(open(res)), open(f"{out}/logs/{m}.log").read()
    ok = r["exit"] == 0 and os.path.exists(o)
    p = receipts.get(m, {})
    rows.append({"module": m, "status": "PASS" if ok else "BLOCKED" if r["timed_out"] or r["exit"] < 0 or "memory" in log else "FAIL",
                 "exit": r["exit"], "wall_s": r["wall_s"], "cpu_s": r["cpu_s"], "peak_rss_mib": r["peak_rss_mib"],
                 "source_sha256": sha(src(m)), "source_equals_receipt": sha(src(m)) == p.get("source_sha256"),
                 "object_sha256": sha(o) if ok else None, "object_equals_receipt": ok and sha(o) == p.get("olean_sha256"),
                 "publisher_seconds": p.get("seconds"), "log_has_sorry_warning": "declaration uses 'sorry'" in log})
    print(m, rows[-1]["status"], r["wall_s"], r["peak_rss_mib"], flush=True)
json.dump({"lean": lean, "lean_sha256": sha(lean), "modules": rows}, open(f"{out}/build.json", "w"), indent=1)
