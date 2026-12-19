import Decoder
import Lean.Util.FoldConsts

open Lean in
run_cmd do
  let env ← getEnv
  let nodes := [``LM10.dot, ``LM10.linear, ``LM10.rms, ``LM10.silu, ``LM10.angle,
    ``LM10.rope, ``LM10.softmax, ``LM10.weights, ``LM10.attend, ``LM10.ffn,
    ``LM10.row, ``LM10.block, ``LM10.trunk, ``LM10.logits, ``LM10.predict,
    ``LM10.nll, ``LM10.selected, ``LM10.selected_exact, ``LM10.selected_loss,
    ``LM10.drop_bound, ``LM10.value_stability, ``LM10.visible_positive, ``LM10.row_causal,
    ``LM10.stack_causal, ``LM10.predict_causal, ``PRNG.FiniteLaw.Law,
    ``PRNG.FiniteLaw.expectation, ``PRNG.FiniteLaw.expectation_map,
    ``PRNG.FiniteLaw.expectation_tv_bound, ``PRNG.FiniteLaw.tv]
  for n in nodes do
    let some ci := env.find? n | throwError "missing declaration"
    for dep in nodes do
      if ci.getUsedConstantsAsSet.contains dep then
        IO.println s!"{n},{dep}"
