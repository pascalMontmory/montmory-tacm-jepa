# Du code Lean aux preuves

[Extract.lean](Extract.lean) relève les constantes référencées dans les types
et les corps de 30 déclarations. Chaque vue conserve toutes les arêtes directes
entre les noms affichés. La flèche va de la dépendance vers son utilisateur,
à l'inverse des colonnes de [edges.csv](edges.csv). Le vert signale les
déclarations de PRNG.FiniteLaw. Une flèche indique une référence vérifiée
par inspection du terme Lean. Elle ne mesure ni coût ni influence numérique.

## Prédiction

```mermaid
flowchart TD
  Law --> softmax
  softmax --> weights
  Law --> weights
  weights --> attend
  expectation --> attend
  attend --> row
  ffn --> row
  row --> block
  block --> trunk
  softmax --> predict
  trunk --> predict
  logits --> predict
  Law --> predict
  predict --> nll
  Law --> expectation
  style Law fill:#bcead9,color:#12352c
  style expectation fill:#bcead9,color:#12352c
```

## Causalité

```mermaid
flowchart TD
  row --> block
  weights --> visible_positive
  weights --> row_causal
  row --> row_causal
  block --> row_causal
  block --> stack_causal
  row_causal --> stack_causal
  predict --> predict_causal
  stack_causal --> predict_causal
```

## Sélection

```mermaid
flowchart TD
  row --> block
  row --> selected
  block --> selected_exact
  selected --> selected_exact
  block --> selected_loss
  selected --> selected_loss
  expectation --> selected_loss
  expectation_map --> selected_loss
  expectation --> expectation_map
  style expectation fill:#bcead9,color:#12352c
  style expectation_map fill:#bcead9,color:#12352c
```

## Stabilité locale

```mermaid
flowchart TD
  value_stability --> drop_bound
  Law --> drop_bound
  expectation --> drop_bound
  tv --> drop_bound
  Law --> value_stability
  expectation --> value_stability
  expectation_tv_bound --> value_stability
  tv --> value_stability
  Law --> expectation
  Law --> expectation_tv_bound
  expectation --> expectation_tv_bound
  tv --> expectation_tv_bound
  Law --> tv
  style Law fill:#bcead9,color:#12352c
  style expectation fill:#bcead9,color:#12352c
  style tv fill:#bcead9,color:#12352c
  style expectation_tv_bound fill:#bcead9,color:#12352c
```
