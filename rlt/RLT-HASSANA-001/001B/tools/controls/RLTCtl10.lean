import PauliBridge.FrameDistance
import PauliBridge.ResponseExportComplete
/-! N10: the registered theorem name with a weakened conclusion. Lean and both checkers should accept the proof;
the statement comparison has to refuse it. -/
namespace PauliBridge.Concrete.Linear
open LeanBB
theorem frame_exact_of_projected_export (ops : List Op) (dst : FaultModel) (d : Nat)
    (ex : ProjectedFaultExport ops dst) (lower : DistanceAtLeast dst d)
    (_upper : ∃ fs, PhysicalFailure ops fs ∧ fs.length = d) :
    ∀ fs, PhysicalFailure ops fs → d ≤ fs.length :=
  lower_of_projected_export ops dst d ex lower
end PauliBridge.Concrete.Linear
