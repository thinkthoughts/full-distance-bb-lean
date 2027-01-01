import Lean
open Lean
/-! RLT-HASSANA-001B-1: for every constant declared by the named modules, print kind, axioms and trust flags as JSON.
Usage: lean --run AxiomAudit.lean MODULE... -/
def kindOf : ConstantInfo → String
  | .axiomInfo _ => "axiom" | .defnInfo _ => "def" | .thmInfo _ => "theorem" | .opaqueInfo _ => "opaque"
  | .quotInfo _ => "quot" | .inductInfo _ => "inductive" | .ctorInfo _ => "ctor" | .recInfo _ => "recursor"

unsafe def main (args : List String) : IO Unit := do
  initSearchPath (← findSysroot)
  let mods := args.map (·.toName)
  let env ← importModules (mods.toArray.map ({ module := · })) {}
  for m in mods do
    let some i := env.getModuleIdx? m | throw <| IO.userError s!"module {m} absent"
    for c in env.header.moduleData[i.toNat]!.constNames do
      let some ci := env.find? c | throw <| IO.userError s!"constant {c} absent"
      let (_, s) := ((CollectAxioms.collect c).run env).run {}
      let j := Json.mkObj [("module", toJson m.toString), ("name", toJson c.toString), ("kind", toJson (kindOf ci)),
        ("internal", toJson c.isInternalDetail), ("axioms", toJson (s.axioms.map (·.toString))),
        ("unsafe", toJson ci.isUnsafe), ("partial", toJson ci.isPartial),
        ("implemented_by", toJson ((Compiler.getImplementedBy? env c).isSome)), ("extern", toJson (isExtern env c))]
      IO.println j.compress
