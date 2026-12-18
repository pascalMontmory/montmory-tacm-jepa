# Montmory TACM-JEPA · CPU research record

[French report and tables](README.md) · [Methods](docs/methods.md) · [Sources](literature/) · [Protocols](protocols/)

## Delayed task in the AB world · 18 December 2026

Across 256 paired runs, the A-only encoder had lower one-step prediction error than the joint E3 code (0.0374 versus 0.2322), yet scored 49.91% versus 89.88% on the delayed task. Adding SIGReg reversed the ranking for E3 but left another invertible encoding behind A alone.

With a persistent random mask, identical latent path distributions can support different task accuracies. The conditional diagnostic uses outcome labels and known code probabilities. These are fixed synthetic encoders. No trained JEPA performance is inferred.

[Study and reproduction](experiments/world_ab/) · [Summary](experiments/world_ab/summary.csv) · [Lean lemmas](experiments/world_ab/World.lean) · [Adaptive sampling without replacement](mathematical_audit/paired_audit/2026-12-18-sans-remise/)

## CPU pilot · 17 December 2026

A centered control variate reduced estimated spherical integration MSE on
Gaussian, shifted and single-axis scale batches in a held-out test. The original
quadratic correction fails for Student t3 because a fourth moment is required.
A bounded version detected 493/500 shifted batches versus 455/500 for standard
SIGReg at similar median CPU cost, with 25 versus 24 false positives. This
follow-up is exploratory. Encoder energy detected persistent drift earlier
than SADL or temporal filtering. Full SADL detected shuffled correspondence
that energy missed. No demonstrated advantage of Markov feedback. Semantic
quality, training speed and native TPU performance remain unknown.

## Reproduce

Linux, Python 3.11.2, Git and C compiler. Run in a fresh checkout. The full
command replaces generated CSVs and logs. Historical repositories remain
external dependencies. Review their respective licenses before use, especially
[Montmory terms](https://github.com/pascalMontmory/montmory-prng-research/blob/main/LICENSE).
No private repository or credentials are required.

```bash
python3 -m venv /tmp/tacm-env
source /tmp/tacm-env/bin/activate
pip install --extra-index-url https://download.pytorch.org/whl/cpu -r requirements.txt
sha256sum -c evidence/SHA256SUMS
bash reproduce.sh
bash reproduce.sh full
```

For the independent table checks alone, run `python3 tests/independent.py`
with the standard library. The [notebooks](notebooks/) automate the CPU
pipeline or a device-gated JAX probe. Accelerator notebooks use the runtime's
JAX and record its version. They have not been executed on Colab.
The Lean file uses Lean 4.8.0 with mathlib revision
b5eba595428809e96f3ed113bc7ba776c5f801ac. Run lake env lean with the absolute
file path from that built mathlib project. No claim of novelty or publication.
