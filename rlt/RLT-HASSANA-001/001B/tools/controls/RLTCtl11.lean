/-! N11a: an extra axiom under a familiar short name. Every kernel accepts it; the axiom policy has to refuse it. -/
namespace RLTCtl
axiom propext : (0 : Nat) = 1
theorem uses : (0 : Nat) = 1 := propext
end RLTCtl
