#!/usr/bin/env python3
"""Regenerate the RLT-HASSANA-001A artifact manifest and theorem inventory from acquired bytes.

usage: python3 build_manifest.py REPO HF_DIR HF_TREE_JSON ZENODO_RECORD_JSON PAPER_PDF OUT_DIR
Needs pyarrow for the dataset index. Output is deterministic for fixed inputs. Upstream scripts are not run.
"""
import collections
import csv
import hashlib
import json
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pyarrow.parquet as pq  # noqa: E402
from static_circuits import cultivation, failure_static, memory_counts, sha256  # noqa: E402

REPO, HF, TREE, ZREC, PDF, OUT = sys.argv[1:7]
COMMIT = "7583c7b356fb837e9d3c5e14358b39ad2acf2207"
BASE = "23c39541caba70ddd4846d8c9593cc116258b7fd"
DATASET = "e276eced5f7669fec8c98246bdf7e214f78ffada"
ROOTS = {"LeanBB", "PauliBridge", "TwoGross512"}
STANDARD = {"propext", "Classical.choice", "Quot.sound"}
load = lambda p: json.load(open(os.path.join(REPO, p)))
git = lambda *a: subprocess.run(["git", "-C", REPO, *a], capture_output=True, check=True).stdout


def blob_oid(data):
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def screen(name, data):
    flags = []
    if data[:4] == b"\x7fELF" or data[:2] == b"MZ" or data[:4] in (b"\xcf\xfa\xed\xfe", b"\xca\xfe\xba\xbe"):
        flags.append("native-executable")
    if data[:2] == b"#!":
        flags.append("script-with-interpreter-line")
    if re.search(rb"-----BEGIN [A-Z ]*PRIVATE KEY|AKIA[0-9A-Z]{16}|gh[pousr]_[A-Za-z0-9]{36}|hf_[A-Za-z0-9]{34}", data):
        flags.append("credential-pattern")
    return flags


# ---- publisher records -----------------------------------------------------------------------
gm, tm = load("gross/CERTIFICATION_MANIFEST.json"), load("two_gross/PACKAGE_MANIFEST.json")
bridge = list(csv.DictReader(open(f"{REPO}/gross/PAULI_BRIDGE_MANIFEST.tsv"), delimiter="\t"))
gc, tc, audit = load("gross/CERTIFIED.json"), load("two_gross/CERTIFIED.json"), load("gross/PAULI_END_TO_END_AUDIT.json")
recorded, lists = {}, {"gross": gm["source_files"], "gross_bridge": bridge, "two_gross": tm["files"]}
for k, files in lists.items():
    for f in files:
        recorded.setdefault(k.split("_bridge")[0] + "/" + f["path"], (f["sha256"], int(f["bytes"]), k))

# ---- git source ------------------------------------------------------------------------------
git_files = []
for row in git("ls-tree", "-r", "-l", "-z", COMMIT).decode().split("\0")[:-1]:
    meta, path = row.split("\t")
    mode, _, oid, size = meta.split()
    data = git("cat-file", "blob", oid)
    digest = hashlib.sha256(data).hexdigest()
    rec = recorded.get(path)
    git_files.append({
        "path": path, "mode": mode, "bytes": len(data), "sha256": digest, "git_blob_sha1": oid,
        "git_blob_recomputed": blob_oid(data) == oid and int(size) == len(data),
        "worktree_equals_commit": sha256(os.path.join(REPO, path)) == digest,
        "publisher_record": "UNLISTED" if rec is None else "MATCH" if rec[0] == digest else "DIFFERS",
        **({"publisher_recorded_sha256": rec[0]} if rec and rec[0] != digest else {}),
        **({"screen_flags": s} if (s := screen(path, data)) else {}),
    })
present = {f["path"] for f in git_files}

# ---- withheld generated files ------------------------------------------------------------------
REQUIRED = {"gross": ("LeanBB/", "certificates/", "source/"), "gross_bridge": ("PauliBridge/", "response_data/"),
            "two_gross": ("LeanBB/", "TwoGross512/", "certificates/", "source/")}
bundles, required_total = [], [0, 0]
for k, files in lists.items():
    pkg, groups = k.split("_bridge")[0], collections.defaultdict(list)
    for f in files:
        if f"{pkg}/{f['path']}" not in present:
            parts = f["path"].split("/")
            groups["/".join(parts[:2]) if len(parts) > 2 else parts[0] + "/*" if len(parts) > 1 else f["path"]].append(f)
    for g, fs in sorted(groups.items()):
        req = fs[0]["path"].startswith(REQUIRED[k])
        size = sum(int(f["bytes"]) for f in fs)
        if req:
            required_total[0] += len(fs)
            required_total[1] += size
        listing = "".join(f"{f['sha256']}  {f['path']}\n" for f in sorted(fs, key=lambda f: f["path"]))
        bundles.append({"publisher_list": k, "group": g, "files": len(fs), "recorded_bytes": size,
                        "used_by_final_build": req, "status": "MISSING",
                        "expected_listing_sha256": hashlib.sha256(listing.encode()).hexdigest()})

# ---- Lean source: declarations, imports, trusted constructs ------------------------------------
DECL = re.compile(r"^(?:@\[[^\]]*\]\s*)*((?:private |protected |noncomputable |partial |unsafe )*)"
                  r"(theorem|lemma|def|abbrev|structure|inductive|instance|class|elab|macro|axiom|opaque)\b[ \t]*([^\s:({\[]+)?")
SUSPECT = ("sorry", "admit", "native_decide", "implemented_by", "extern", "unsafe", "ofReduceBool",
           "ofReduceNat", "trustCompiler", "skipKernelTC", "axiom", "opaque")
inventory, graph, loaders, suspects, kernel_decide = [], {"gross": {}, "two_gross": {}}, [], collections.defaultdict(list), 0


def strip_comments(s):
    out, i, depth = [], 0, 0
    while i < len(s):
        if s.startswith("/-", i):
            depth, i = depth + 1, i + 2
        elif depth and s.startswith("-/", i):
            depth, i = depth - 1, i + 2
        elif not depth and s.startswith("--", i):
            i = s.find("\n", i) if s.find("\n", i) >= 0 else len(s)
        else:
            out.append(s[i] if not depth or s[i] == "\n" else " ")
            i += 1
    return "".join(out)


for path in sorted(p for p in present if p.endswith(".lean")):
    pkg, rel = path.split("/", 1)
    module, text = rel[:-5].replace("/", "."), open(f"{REPO}/{path}").read()
    code = strip_comments(text)
    graph[pkg][module] = re.findall(r"^import (\S+)", code, re.M)
    printed = set(re.findall(r"#print axioms (\S+)", code))
    body = re.sub(r"#print axioms \S+", "", code)
    kernel_decide += body.count("decide +kernel")
    loaders += [{"module": module, "package": pkg, "loader": a, "fixture": b}
                for a, b in re.findall(r"(\w+FromFile) \"([^\"]+)\"", body) if "path" not in b]
    for w in SUSPECT:
        if re.search(rf"\b{w}\b", body):
            suspects[w].append(path)
    scope = []
    for n, line in enumerate(body.split("\n"), 1):
        if m := re.match(r"(namespace|section|noncomputable section|end)\b\s*(\S*)", line):
            if m[1] == "namespace":
                scope.append(m[2])
            elif m[1] != "end":
                scope.append(None)
            elif scope:
                scope.pop()
        elif (m := DECL.match(line)) and (m[3] or m[2] == "instance"):
            name = m[3] or "(anonymous)"
            inventory.append([pkg, module, n, m[2], ".".join([s for s in scope if s] + [name]),
                              "yes" if name in printed else "no"])


def closure(start, g):
    seen, todo = set(), [start]
    while todo:
        x = todo.pop()
        if x not in seen:
            seen.add(x)
            todo += [y for y in g.get(x, []) if y.split(".")[0] in ROOTS]
    return seen


reported = {k: v["imports"] for part in ("baseline_closure", "bridge_closure") for k, v in audit[part].items()}
combined = {**reported, **graph["gross"]}


def closure_row(theorem, module, g, have, basis):
    c = closure(module, g)
    return {"theorem": theorem, "module": module, "import_graph_basis": basis, "project_modules_reached": len(c),
            "present": len(c & set(have)), "missing": len(c - set(have))}


closures = [
    closure_row("PauliBridge.QuantumDistance.end_to_end_both", "PauliBridge.QuantumDistanceBoth", combined, graph["gross"],
                "released imports; publisher audit imports for withheld modules"),
    closure_row("LeanBB.GrossCertified.exact_distance_both", "LeanBB.GrossCertified", combined, graph["gross"],
                "released imports; publisher audit imports for withheld modules"),
    closure_row("TwoGross512.Certified.exact_distance_both", "TwoGross512.Certified", graph["two_gross"], graph["two_gross"],
                "released imports only; lower bound, since withheld modules import further modules"),
]
library = {}
for pkg in graph:
    ready = {m for m in graph[pkg] if closure(m, graph[pkg]) <= set(graph[pkg])}
    listed = set(open(f"{REPO}/{pkg}/LIBRARY_MODULES.txt").read().split())
    library[pkg] = {"released_modules": len(graph[pkg]), "import_complete": len(ready), "publisher_library_list": len(listed),
                    "listed_but_import_incomplete": sorted(listed - ready), "import_complete_but_unlisted": sorted(ready - listed)}

# ---- receipts --------------------------------------------------------------------------------
receipts = {}
for pkg, name, k in (("gross", "gross", "gross"), ("gross", "pauli_bridge", "gross_bridge"), ("two_gross", "two_gross", "two_gross")):
    rows = [json.loads(x) for x in open(f"{REPO}/{pkg}/receipts/{name}.jsonl")]
    sec = [r["seconds"] for r in rows if "seconds" in r]
    receipts[k] = {
        "rows": len(rows), "with_exit_code": sum("exit_code" in r for r in rows),
        "exit_code_zero": sum(r.get("exit_code") == 0 for r in rows),
        "without_axiom_field": sum("axioms" not in r for r in rows),
        "axioms_outside_standard_three": sorted({a for r in rows for a in r.get("axioms", [])} - STANDARD),
        "source_sha256_disagreeing_with_manifest": sum(
            recorded.get(f"{pkg}/{r['module'].replace('.', '/')}.lean", ("",))[0] != r["source_sha256"] for r in rows),
        "reported_seconds_sum": round(sum(sec), 1), "reported_seconds_max": max(sec)}
bridge_like = [f["path"] for f in tm["files"] if f["path"].endswith(".lean") and
               re.search(r"Pauli|Bridge|Physical|Coupling|Backward|SourceX|SourceZ|ExportCheck|Reference|Quantum", f["path"])]

# ---- dataset ---------------------------------------------------------------------------------
sums = dict(reversed(x.split(None, 1)) for x in open(f"{HF}/SHA256SUMS").read().splitlines())
REGISTERED = ("gross_d12_432q/", "two_gross_d18_576q_512layers/", "cultivation_t_d5_42q/")
dataset = []
for e in json.load(open(TREE)):
    if e["type"] != "file":
        continue
    data = open(f"{HF}/{e['path']}", "rb").read()
    digest = hashlib.sha256(data).hexdigest()
    platform = e["lfs"]["oid"] == digest if "lfs" in e else blob_oid(data) == e["oid"]
    dataset.append({"path": e["path"], "bytes": len(data), "sha256": digest, "registered_subject": e["path"].startswith(REGISTERED),
                    "platform_object_id": "MATCH" if platform and len(data) == e["size"] else "DIFFERS",
                    "publisher_SHA256SUMS": "UNLISTED" if e["path"] not in sums else
                    "MATCH" if sums[e["path"]] == digest else "DIFFERS",
                    **({"screen_flags": s} if (s := screen(e["path"], data)) else {})})
have = {d["path"]: d["sha256"] for d in dataset}
index = pq.read_table(f"{HF}/circuits.parquet").to_pylist()

# ---- circuit reconciliation --------------------------------------------------------------------
provenance = {"gross": "gross/provenance/gross_{}/circuit.stim", "two_gross": "two_gross/provenance/circuits/{}.stim"}
circuits = []
for pkg, folder, cert in (("gross", "gross_d12_432q", gc), ("two_gross", "two_gross_d18_576q_512layers", tc)):
    for b in "XZ":
        p = f"{folder}/{b}.stim"
        src = {f"{pkg}/CERTIFIED.json": cert["circuit_sha256"][b], "dataset SHA256SUMS": sums[p],
               "dataset circuits.parquet": next(r["sha256"] for r in index if r["circuit"] == p),
               f"dataset {b}_failure.json": json.load(open(f"{HF}/{folder}/{b}_failure.json"))["circuit_sha256"],
               "manifest entry " + provenance[pkg].format(b): recorded[provenance[pkg].format(b)][0]}
        if pkg == "gross":
            src["gross/CERTIFICATION_MANIFEST.json"] = gm["circuit_sha256"][b]
            src[f"gross/GROSS_{b}_CERTIFIED.json"] = load(f"gross/GROSS_{b}_CERTIFIED.json").get("circuit_sha256")
            src["gross/PAULI_END_TO_END_AUDIT.json"] = audit["frozen_input_sha256"][b]
        row = {"subject": f"{pkg} {b}", "file": p, "independently_computed_sha256": have[p],
               "publisher_records": {k: "ABSENT" if v is None else "MATCH" if v == have[p] else "DIFFERS" for k, v in src.items()},
               "static_counts": memory_counts(f"{HF}/{p}"),
               "failure_set_static_check": failure_static(f"{HF}/{p}", f"{HF}/{folder}/{b}_failure.json")}
        if pkg == "gross":
            lean = sorted([int(x), int(y)] for x, y in
                          re.findall(r"⟨(\d+),(\d+)⟩", open(f"{REPO}/gross/PauliBridge/Full{b}Base.lean").read()))
            row["lean_physical_witness"] = {
                "source": f"gross/PauliBridge/Full{b}Base.lean", "location_pauli_pairs": lean,
                "same_fault_set_as_dataset_failure_file": lean == row["failure_set_static_check"]["location_pauli_pairs"]}
        circuits.append(row)
cult = f"{HF}/cultivation_t_d5_42q"
cult_row = next(r for r in index if r["basis"] == "T")
cf = json.load(open(f"{cult}/failure.json"))
code = json.load(open(f"{cult}/code.json"))
cultivation_row = {
    "subject": "cultivation", "file": "cultivation_t_d5_42q/circuit.json",
    "independently_computed_sha256": have["cultivation_t_d5_42q/circuit.json"],
    "publisher_records": {k: "MATCH" if v == have["cultivation_t_d5_42q/circuit.json"] else "DIFFERS" for k, v in {
        "dataset SHA256SUMS": sums["cultivation_t_d5_42q/circuit.json"], "dataset circuits.parquet": cult_row["sha256"],
        "dataset failure.json": cf["circuit_sha256"]}.items()},
    "certification_record_in_git": "MISSING", "static_comparison": cultivation(cult),
    "failure_set_static_check": {"listed_faults": len(cf["faults"]), "all_on_output_data_qubits": all(
        f["qubit"] in code["data_qubits"] for f in cf["faults"]), "all_pauli_Z": all(f["pauli"] == "Z" for f in cf["faults"]),
        "layers": sorted({f["layer"] for f in cf["faults"]})}}

# ---- manuscript --------------------------------------------------------------------------------
z = json.load(open(ZREC))
pdf = open(PDF, "rb").read()
paper = {"file": os.path.basename(PDF), "record": z["id"], "doi": z["doi"], "bytes": len(pdf), "sha256": hashlib.sha256(pdf).hexdigest(),
         "md5": hashlib.md5(pdf).hexdigest(), "starts_with_pdf_header": pdf.startswith(b"%PDF-"),
         "publisher_md5": "MATCH" if z["files"][0]["checksum"] == "md5:" + hashlib.md5(pdf).hexdigest() else "DIFFERS",
         "deposit_file_count": len(z["files"]), "license": z["metadata"]["license"]["id"], "included_in_this_commit": False}

count = lambda rows, k: dict(sorted(collections.Counter(r[k] for r in rows).items()))
manifest = {
    "schema": "rlt-hassana-001a-artifact-manifest/1",
    "phase": "RLT-HASSANA-001A", "developer_output": True, "independent_acceptance": "NOT_RUN",
    "evidence_classes": {
        "independent_observation": "computed here from acquired bytes: hashes, sizes, text counts, comparisons, import reachability",
        "publisher_reported": "copied from upstream records: receipts, axioms, timings, recorded sizes, theorem status",
        "status_words": "MATCH/DIFFERS compare bytes; ABSENT means the record has no such field; UNLISTED means no record covers the file; MISSING means absent from every public artifact acquired"},
    "subjects": {
        "git": {"upstream": "https://github.com/leochlon/full-distance-bb-lean", "commit": COMMIT,
                "tree": git("rev-parse", COMMIT + "^{tree}").decode().strip(), "phase_base_commit": BASE,
                "upstream_paths_changed_between_subject_and_base": [
                    p for p in git("diff", "--name-only", COMMIT, BASE).decode().split() if not p.startswith("rlt/")],
                "license": "CC BY-NC 4.0"},
        "dataset": {"repository": "leochl/full-distance-bb-circuits", "revision": DATASET, "license": "CC BY-NC 4.0",
                    "included_in_this_commit": False},
        "manuscript": paper},
    "summary": {
        "git_files": len(git_files), "git_bytes": sum(f["bytes"] for f in git_files),
        "git_publisher_record": count(git_files, "publisher_record"), "git_modes": count(git_files, "mode"),
        "dataset_files": len(dataset), "dataset_bytes": sum(f["bytes"] for f in dataset),
        "dataset_publisher_SHA256SUMS": count(dataset, "publisher_SHA256SUMS"),
        "dataset_platform_object_id": count(dataset, "platform_object_id"),
        "dataset_index_rows": len(index),
        "dataset_index_sha256_matches": sum(have[r["circuit"]] == r["sha256"] for r in index),
        "withheld_files_used_by_final_builds": required_total[0], "withheld_bytes_used_by_final_builds": required_total[1],
        "withheld_files_all": sum(b["files"] for b in bundles), "withheld_bytes_all": sum(b["recorded_bytes"] for b in bundles)},
    "circuits": circuits + [cultivation_row],
    "record_identities": {
        "gross/CERTIFICATION_MANIFEST.json": {
            "computed_sha256": sha256(f"{REPO}/gross/CERTIFICATION_MANIFEST.json"), "CERTIFIED.json_manifest_sha256": gc["manifest_sha256"],
            "manuscript_abbreviation": "8911c8aa...8d9"},
        "two_gross/PACKAGE_MANIFEST.json": {
            "computed_sha256": sha256(f"{REPO}/two_gross/PACKAGE_MANIFEST.json"), "CERTIFIED.json_manifest_sha256": tc["manifest_sha256"],
            "recorded_hash_belongs_to": [f["path"] for f in tm["files"] if f["sha256"] == tc["manifest_sha256"]],
            "manuscript_abbreviation": "adadc624...bc4"},
        "gross_source_bytes": {"sum_of_manifest_entries": sum(f["bytes"] for f in gm["source_files"]), "CERTIFIED.json": gc["source_bytes"]}},
    "lean_static": {
        "released_modules": {k: len(v) for k, v in graph.items()}, "declarations_inventoried": len(inventory),
        "trusted_construct_scan_outside_comments": {w: suspects.get(w, []) for w in SUSPECT},
        "decide_plus_kernel_occurrences": kernel_decide, "fixture_reads_at_elaboration": loaders,
        "closures": closures, "library_subset": library,
        "two_gross_circuit_bridge_modules_in_publisher_manifest": bridge_like},
    "receipts_publisher_reported": receipts,
    "publisher_audit_limits": audit["provenance_limits"],
    "missing": {
        "generated_bundles": bundles,
        "two_gross_circuit_bridge": {
            "status": "MISSING", "evidence": "No circuit-byte, interpreter, export or reference module for two-gross appears in "
            "the released sources, PACKAGE_MANIFEST.json or receipts; frame_exact_of_projected_export is instantiated for the gross circuits only."},
        "cultivation_proof": {"status": "MISSING", "named_in_manuscript": [
            "InstrumentPath.execute_phase_eq_pathSum", "FrozenInstrument.all_slots_parsed", "FrozenInstrument.frozen_stream_pathSum",
            "StaticCSS.exact_static_Pauli_distance_five"], "final_distance_theorem_name": "not stated in any acquired artifact",
            "manuscript_hash_abbreviations": {"design": "290b39a9...7c98", "code data": "0f99e2e1...6ae5", "frozen package": "44aa5399...bc1b"}}},
    "git_files": git_files, "dataset_files": dataset,
}
os.makedirs(OUT, exist_ok=True)
with open(f"{OUT}/ARTIFACT-MANIFEST.json", "w") as f:
    json.dump(manifest, f, indent=1, ensure_ascii=False)
    f.write("\n")
with open(f"{OUT}/DECLARATION-INVENTORY.tsv", "w") as f:
    f.write("package\tmodule\tline\tkind\tqualified_name\taxiom_print_requested\n")
    f.writelines("\t".join(map(str, r)) + "\n" for r in inventory)
