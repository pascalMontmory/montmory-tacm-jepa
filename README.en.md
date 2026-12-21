# Montmory TACM-JEPA · CPU research record

[French report and tables](README.md) · [Methods](docs/methods.md) · [Sources](literature/) · [Protocols](protocols/)

## LM-01 to LM-26 · Autoregressive language modelling

LM-01 through LM-06 use a small character-level Transformer. LM-07
and LM-08 evaluate frozen SmolLM2-135M with a book-specific frequency table.
LM-09 measures full-parameter SGD steps and checks output gradients on CPU.

- [LM-01](experiments/lm01/) — Persistent horizon sampling beats independent sampling in three of eight Shakespeare runs.
- [LM-02](experiments/lm02/) — During training, the calibrated frequency prior beats a fixed weight of 0.9 on *Fantine* and loses on Shakespeare.
- [LM-03](experiments/lm03/) — Stratifying windows by character rarity lowers estimated gradient noise at step 200 on average. Final test loss differences remain inconclusive.
- [LM-04](experiments/lm04/) — All 16 pilots keep equal quotas. With 25% fewer training targets, mean loss increases beyond the chosen margin on both texts.
- [LM-05](experiments/lm05/) — Histogram pairing beats uniform subsampling on gradient accuracy in 9 of 192 batches. Even optimal pairing with known gradients wins in only 66 batches.
- [LM-06](experiments/lm06/) — Conditional calibration beats the fixed prior in 32 of 32 pairs. Most of the gain survives without retraining. The comparison with a global weight is inconclusive on Jules Verne.
- [LM-07](experiments/lm07/) — Adaptive weighting misses its primary criterion. Simple probability interpolation lowers perplexity on all four initial excerpts and four disjoint book endings.
- [LM-08](experiments/lm08/) — At up to 2,048 tokens of context, online memory lowers perplexity on three of four passages. The small loss on Holmes misses the stated criterion.
- [LM-08 · language comparison](experiments/lm08/aligned/) — Larger memory gains in French on all ten pairs with consistent language labels. Tokenization and translation remain confounders.
- [LM-09](experiments/lm09/) — Projecting only supervised positions reduces CPU step time with 128 targets out of 512. The study also tests a blockwise loss under full supervision.
- [LM-10](experiments/lm10/) — Lean decoder and dependency graphs. Selecting final queries while keeping all keys and values reduced CPU forward and backward time by 2.53%, below the 5% threshold.
- [LM-11](experiments/lm11/) — Key extrema certify no block removals. Dense controls identify 39.93% of visible scores removable under a 1% attention mass budget for blocks of 16.
- [LM-12](experiments/lm12/) — Rank-48 PCA screens 15.90% of visible scores at 1% mass. Filtering costs more multiplications than it saves.
- [LM-13](experiments/lm13/) — Sharing prefix values on two heads saves 5.45% of local QK and AV products with under 1% relative output error on each of four adjacent windows.
- [LM-14](experiments/lm14/) — Full-parameter gradient checks pass for LM-13. Sharing across 35 heads fails the loss or gradient threshold on every test window.
- [LM-15](experiments/lm15/) — MLP channel removal and selective weight gradients. All four variants exceed 1% relative gradient error.
- [LM-16 to LM-20](experiments/lm16-20/) — 112 small Transformer runs. Target frequency control improves all 16 pairs, below the prespecified practical threshold.
- [LM-21](experiments/lm21/) — Bias-free output matrix control improves early tied-model loss, with no lasting gain at 1,024 steps. Frozen SmolLM2 shows lower tied gradient variance.
- [LM-22](experiments/lm22/) — Adaptive control wins 13 of 16 pairs against dense training and 8 of 16 against fixed control at 1,024 steps.
- [LM-23](experiments/lm23/) — Fixed and adaptive controls each win 10 of 16 pairs at a four-second CPU budget. Neither meets the criteria.
- [LM-24](experiments/lm24/) — Full SmolLM2 fine-tuning with SGD. The correction wins two of four pairs after twelve steps.
- [LM-25](experiments/lm25/) — On 100 constrained arithmetic problems the hybrid solves 78, the base model 80, and both contrastive and neutral prompts 81.
- [LM-26](experiments/lm26/) — Spectral learning solves all 3,328 binary remainder tests. Adam with squared error ties it in all five runs.

Run `bash experiments/check_lm.sh` to check local Lean source hashes and
recompute statistics from the recorded data. Each study includes its
protocol, Lean source, raw measurements and replay commands.

## AB-20 through AB-22 · Which labels to acquire and when?

A small JEPA is evaluated on 512 held-out contexts per seed. Policies acquire at most 64 delayed labels. The useful bit remains visible in the input.

- [AB-20](experiments/world_ab20/) — With active sampling, plain supervision reached 85.58% versus 83.38% for the Anchor threshold.
- [AB-21](experiments/world_ab21/) — Reserving 16 labels for diagnosis yielded 82.38% versus 84.87% for training directly on all 64.
- [AB-22](experiments/world_ab22/) — Spacing identical uniform labels improved the sample mean by 1.29 points. Timing effects remain uncertain. Upfront active selection uses an untrained head.

Seeds differ between studies. Lean checks [expected accuracy](experiments/world_ab20/Transfer.lean), [alignment](experiments/world_ab21/Alignment.lean) and [the budget](experiments/world_ab22/Budget.lean). [Disjoint pair extension](mathematical_audit/paired_audit/2026-12-18-appariement/). Scores come from CPU experiments.

## AB-18 and AB-19 · Four directions and a few delayed labels

- [AB-18 · 96 runs](experiments/world_ab18/) — Both two-lag methods achieved 100% on A and 89.94% on B. The advantage of spectral control remains uncertain.
- [AB-19 · 84 runs](experiments/world_ab19/) — With 64 labeled episodes, TACM-Anchor reached 99.03% on A and 90.03% on B. Plain auxiliary supervision also met both targets. There are only 16 possible input states.
- [Lean proofs for AB-16 through AB-19](mathematical_audit/learned/) — The Anchor penalty can vanish despite 37.5% errors on the bank. [16-file audit](evidence/lean-ab19/audit.json) · [Near-pair extension](mathematical_audit/paired_audit/2026-12-18-proximite/)

Lean checks mathematical properties. Python checks the experimental results and computes the confidence intervals.

## AB-16 and AB-17 · Does a small JEPA learn both factors?

**None of the eight AB-17 methods reached both 98% on current A and 90% on future B.** These CPU experiments use linear probes on trained models in a synthetic world.

- [AB-16 · 50 runs](experiments/world_ab16/) — Two-step contrast matched the one-step penalty at 90.06% on B. Both reduced A accuracy relative to SIGReg.
- [AB-17 · 96 runs](experiments/world_ab17/) — Exponential smoothing reached 97.31% on A and 83.45% on B. Its advantage over instantaneous feedback remains uncertain.

Each study uses different seeds. Checkpoints, traces and verification scripts are included. The training results are empirical.

## AB-10 through AB-15 · What can an auditor verify?

**Two encoders can have identical response distributions under relative commands while their optimal future prediction accuracies are 90% and 50%.** This is a synthetic counterexample with fixed encoders. No trained JEPA model was evaluated.

| Study | Finding and scope |
|---|---|
| [AB-10 and AB-11](experiments/world_ab10/) | Abstention alone fails outside calibration. Repeating a context can change detection. |
| [AB-12](mathematical_audit/passive/) | With 512 passive observations, 2²⁴ uniform contexts and at most 5% false alarms for each useful rule, defect detection cannot exceed 5.2496%. |
| [AB-13](mathematical_audit/active/) | In the paired model, 256 pairs yield 94.10% detection under a 20% conditional drift cap. |
| [AB-14](mathematical_audit/semantic/) | A reset with a stable key or delayed labels can distinguish the two encoders. |
| [AB-15](mathematical_audit/sequential/) | Stopping when the verdict is certain preserves every decision. The 17-label test needs 14.36 labels on average for the useful code and 12.30 for the masked code. |

[Lean compilation of 15 files](evidence/lean-ab15/audit.json) · [Adaptive sampling](mathematical_audit/paired_audit/2026-12-18-tickets/) · [Separately checked collision extension](mathematical_audit/paired_audit/2026-12-18-collisions/)

Lean checks the formal statements. Python checks the numerical tables separately. Budgets and assumptions vary across studies.

## AB-04 through AB-09 · When can we trust an alarm?

**The trace-free cubic diagnostic detected 87.89% of batches missing the target signal. It also flagged 87.65% of informative batches when the task required four factors.** These audits use fixed synthetic representations and future labels. An alarm alone cannot justify changing an encoder.

| Validation | Deficient batches detected out of 2,048 | Comparator on the same batches |
|---|---:|---:|
| [AB-07 · Noise and rotation](experiments/world_ab04/) | 1,015 with two moments | 392 with the best tested comparator |
| [AB-09 · Parity](experiments/world_ab08/) | 1,800 with the trace-free cubic | 1,227 with the raw cubic |

Compare within rows. AB-07 used 128 examples per batch and AB-09 used 256, with different codes and thresholds.

[AB-07 review](experiments/world_ab04/review07.md) · [AB-09 review](experiments/world_ab08/review.md) · [Lean parity proofs](experiments/world_ab08/Parity.lean) · [Block audit](mathematical_audit/paired_audit/2026-12-18-blocs/)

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
