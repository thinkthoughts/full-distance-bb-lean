"""Independent reader for lean4export NDJSON 3.1.0: dependency closure, axiom identity, per-target engine verdicts.

An engine's exit status is recorded and never used as a verdict. Literal dependencies follow the rule registered in
RV-DEV-018 (Nat; String, String.ofList, Char.ofNat), which has no registered table for Lean 4.27.0-rc1, so dependency
completeness is reported as NOT_ASSESSED whatever this reader finds."""
import hashlib
import json
import sys

STANDARD = ("propext", "Classical.choice", "Quot.sound")
H = lambda *a: hashlib.sha256(json.dumps(a, separators=(",", ":"), ensure_ascii=False).encode()).digest()[:16].hex()


class Export:
    def __init__(self, path):
        names, levels, self.eh, self.ec = {0: ""}, {0: "0"}, {}, {}
        self.owner, self.decl, self.meta, self.duplicates = {}, {}, None, []
        empty = frozenset()
        for line in open(path, encoding="utf-8"):
            d = json.loads(line)
            if "in" in d:
                part = d.get("str") or d.get("num")
                s = str(part["str"]) if "str" in d else str(part["i"])
                names[d["in"]] = (names[part["pre"]] + "." if part["pre"] else "") + s
            elif "il" in d:
                k = next(x for x in d if x != "il")
                v = d[k]
                levels[d["il"]] = H("L", k, names[v] if k == "param" else [levels[x] for x in (v if isinstance(v, list) else [v])])
            elif "ie" in d:
                k = next(x for x in d if x != "ie")
                v, e, c = d[k], self.eh, self.ec
                if k == "const":
                    h, s = H("C", names[v["name"]], [levels[u] for u in v["us"]]), frozenset((names[v["name"]],))
                elif k == "app":
                    h, s = H("A", e[v["fn"]], e[v["arg"]]), self.join(c[v["fn"]], c[v["arg"]])
                elif k in ("lam", "forallE"):
                    h, s = H(k, e[v["type"]], e[v["body"]]), self.join(c[v["type"]], c[v["body"]])
                elif k == "letE":
                    h = H(k, e[v["type"]], e[v["value"]], e[v["body"]])
                    s = self.join(self.join(c[v["type"]], c[v["value"]]), c[v["body"]])
                elif k == "proj":
                    h, s = H(k, names[v["typeName"]], v["idx"], e[v["struct"]]), self.join(c[v["struct"]], frozenset((names[v["typeName"]],)))
                elif k == "natVal":
                    h, s = H(k, v), frozenset(("Nat",))
                elif k == "strVal":
                    h, s = H(k, v), frozenset(("String", "String.ofList", "Char.ofNat"))
                elif k == "sort":
                    h, s = H(k, levels[v]), empty
                elif k == "bvar":
                    h, s = H(k, v), empty
                elif k == "mdata":
                    h, s = e[v["expr"]], c[v["expr"]]
                else:
                    raise ValueError(f"unknown expression {k}")
                e[d["ie"]], c[d["ie"]] = h, s
            elif "meta" in d:
                self.meta = d["meta"]
            else:
                k = next(iter(d))
                self.add(k, d[k], names)
        del self.eh, self.ec

    def join(self, a, b):
        if a >= b:
            return a
        if b >= a:
            return b
        return a | b

    def add(self, kind, v, names):
        e, c = self.eh, self.ec
        for x in v if isinstance(v, list) else [v]:
            if kind == "inductive":
                parts = [(names[y["name"]], g, y) for g in ("types", "ctors", "recs") for y in x[g]]
                deps, body = frozenset(), []
                for n, g, y in parts:
                    deps |= c[y["type"]]
                    rules = [[names[r["ctor"]], r["nfields"], e[r["rhs"]]] for r in y.get("rules", [])]
                    for r in y.get("rules", []):
                        deps |= c[r["rhs"]]
                    body.append([n, g, e[y["type"]], rules])
                head, h, t = parts[0][0], H("I", body), None
                members = [p[0] for p in parts]
                deps -= set(members)
            else:
                head, t = names[x["name"]], e[x["type"]]
                deps = c[x["type"]] | (c[x["value"]] if "value" in x else frozenset())
                h = H(kind, t, e[x["value"]] if "value" in x else None, x.get("kind"))
                members = [head]
            if any(m in self.owner for m in members):
                self.duplicates.append(head)
            self.decl[head] = {"kind": kind, "hash": h, "type": t, "deps": deps, "members": members,
                               "type_deps": c[x["type"]] if kind != "inductive" else deps}
            for m in members:
                self.owner[m] = head

    def closure(self, roots):
        seen, missing, todo = set(), set(), list(roots)
        while todo:
            n = todo.pop()
            o = self.owner.get(n)
            if o is None:
                missing.add(n)
            elif o not in seen:
                seen.add(o)
                todo += self.decl[o]["deps"]
        return seen, missing

    def statement_digest(self, name):
        d = self.decl[name]
        c, _ = self.closure(d["type_deps"])
        return hashlib.sha256(json.dumps([name, d["type"], sorted((n, self.decl[n]["hash"]) for n in c)]).encode()).hexdigest()

    def axioms(self, name):
        return sorted(n for n in self.closure([name])[0] if self.decl[n]["kind"] == "axiom")


def norm(s):
    return s.replace("«", "").replace("»", "")


def engine_rows(path, kind):
    """{normalised name: [verdict, ...]} from raw engine output, or None when no usable output exists."""
    rows = {}
    try:
        if kind == "oxilean":
            items = [(d["name"], d["verdict"]) for d in json.load(open(path))["decls"]]
        else:
            items = [(d["name"], d["verdict"]) for d in map(json.loads, open(path))]
    except (OSError, ValueError, KeyError):
        return None
    for n, v in items:
        rows.setdefault(norm(n), []).append(v)
    return rows


def judge(x, target, rows, kind, res):
    """Verdict for a target with everything it rests on, as read by this reader."""
    if rows is None:
        return {"verdict": "INCOMPLETE", "why": "no usable output", "timed_out": res["timed_out"], "exit": res["exit"]}
    if target not in x.decl:
        return {"verdict": "INCOMPLETE", "why": "target absent from export"}
    c, missing = x.closure([target])
    bad = {}
    for o in c:
        for m in x.decl[o]["members"] if kind == "nanoda" else [o]:
            v = rows.get(norm(m))
            if v != ["verified"]:
                bad[m] = "absent" if v is None else "/".join(v)
    kinds = set(bad.values())
    verdict = ("PASS" if not bad and not missing else "REJECTED" if "rejected" in kinds else "INCOMPLETE" if missing or "absent" in kinds
               else "UNSUPPORTED")
    return {"verdict": verdict, "local": "/".join(rows.get(norm(target), ["absent"])), "closure_declarations": len(c),
            "not_verified": dict(sorted(bad.items())[:20]), "not_verified_count": len(bad), "missing_from_export": sorted(missing)[:20]}


if __name__ == "__main__":
    x = Export(sys.argv[1])
    for t in sys.argv[2:]:
        print(t, x.statement_digest(t), x.axioms(t), len(x.closure([t])[0]))
