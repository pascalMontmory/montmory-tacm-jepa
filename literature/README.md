# Corpus et antériorités / Prior work

* [I-JEPA](https://arxiv.org/abs/2301.08243) predicts representations of masked blocks from context.
  [LeJEPA](https://arxiv.org/abs/2511.08544) couples prediction/invariance and distribution matching.
  The historical rbalestr-lab/lejepa URL resolves by GitHub API to
  [galilai-group/lejepa](https://github.com/galilai-group/lejepa). MINIMAL.md uses 256 directions.
* [LeWorldModel](https://arxiv.org/abs/2603.19312) predicts the next embedding.
  [INTACT](https://arxiv.org/abs/2607.26056) aligns learning with goal-conditioned control.
  Its [implementation](https://github.com/zju3dv/INTACT-JEPA) uses 1024 directions by default
  in module.py and points to a [separate SADL implementation](https://github.com/zju3dv/SADL).
  [SADL](https://arxiv.org/abs/2611.21596) explicitly targets encoder failure hidden by projection.
  December social claims are excluded as evidence.
* [Epps–Pulley](https://academic.oup.com/biomet/article-abstract/70/3/723/248040)
  motivates empirical characteristic functions. A finite weighted Fourier feature
  discrepancy is a squared [MMD](https://www.gatsby.ucl.ac.uk/~gretton/mmd/mmd)
  for that feature kernel, without universal identification from finite features.
* [VICReg](https://arxiv.org/abs/2105.04906) already regularizes variance and covariance.
  [Weak-SIGReg](https://arxiv.org/abs/2603.05924) is a direct covariance comparator.
  [Orthogonal sampling](https://proceedings.mlr.press/v89/rowland19a.html),
  [QMC in 3D](https://arxiv.org/abs/2309.11713) and
  [Markovian slices](https://arxiv.org/abs/2301.03749) predate this pilot in sliced
  Wasserstein estimation. Their gains need separate testing for SIGReg.
* Originalité possible à vérifier uniquement pour une politique temporelle mesurable
  à coût égal qui améliore SADL et une alarme simple. Aucun droit de priorité revendiqué.
