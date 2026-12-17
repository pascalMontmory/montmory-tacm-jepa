# Experimental record

Source revisions in fetch.sh. [INTACT](https://github.com/zju3dv/INTACT-JEPA/tree/f0907464299f29a19844fdcae835f8a47749e5d9)
was inspected separately. The audit covered tracked inventories, source differences,
scientific entry points, protocols and selected records. No line-by-line certification
of every archive, spreadsheet, historical notebook or binary. No pilot.py found
in the source snapshots. All published evidence uses public sources and new synthetic data.

* raw.csv stores 80,955 observations, including null calibration, 15 distributions
  and a fixed shifted batch. N, d, K and intensity h vary together except the last
  K contrast. See bank.py for laws. Joint uses a random sign times the first coordinate
  for the second, giving normal marginals and equal absolute values. Radial fixes radius
  √d. Rare adds an offset with probability .03. Threefry is JAX float32 converted to
  double, Philox is NumPy, Montmory uses the C stream and clipped inverse normal.
  Sobol uses SciPy LMS scrambling plus digital shift. QR uses a reduced basis.
  Hadamard randomizes rows and column signs. The official arm calls EppsPulley with
  normalized Gaussian draws at matched K. Across libraries RNG, dtype and overhead
  differ. This is not a pure engine throughput comparison.
* errors.csv uses 32768 fresh directions for the fixed-batch reference. Bias and RMSE
  for axes include target mismatch. Coverage is squared trace over squared Frobenius
  norm of direction Gram. Lag product is squared adjacent inner product. rho1 is
  between replicate scores, not chain correlation. AR1 and weight ESS are proxies.
  bytes_av only counts directions and per-slice scores. us includes generation and
  diagnostic, excludes data and logging. CPU heterogeneity and fixed method ordering
  limit timing comparisons. The adaptive axis proposal mixes 40% uniform with 60%
  proportional to absolute second moment error. Bandit breaks ties by index, favoring
  axis zero where the scale defect lies. Its high score is confounded.
* trajectory.csv uses fresh 32×8 Gaussian batches over ten steps. The projector
  standardizes within batch. The common shift grows by .05 per coordinate after
  step 1. Alignment rolls sample indices; endpoint shrinks Z; transient injects
  one shift. The energy alarm is one minus centered energy fraction. SADL alarms
  use bridge only, SIGReg uses Z only. The Markov filter assumes onset .05,
  persistence .90 and heuristic log likelihood ratio 20(moment−.12).
  Early counts are cumulative, including pre-onset alarms. No learned forecasting.
* optimization.csv uses 20 seeds, Adam .04 for 50 updates of H. Every loss includes
  .03 SIGReg on standardized Z. Additional terms carry .01. Moment penalizes column
  means and variance errors. Feedback scales it by the detached posterior. Median
  pair-distance error compares to √(2 median χ²₈). Cosine at all-zero is undefined
  despite the numerical zero placeholder. Timing includes extra repeated endpoint
  evaluation for SADL variants, excluding diagnostics. Do not rank speed from this.
* Protocol 002 estimates error on fresh batches. Bootstrap bounds are approximate,
  conditional on the simulation model, with finite reference noise. Protocols are
  local versioned commitments, pushed together after execution, without external
  timestamp registration. Protocol 002 uses its own Bonferroni rule for MSE.
  No semantic or deployment endpoint was tested. The time-matched pilot is post hoc,
  using 999 calibration and 500 test draws per law and random method order. Peak
  traced bytes refer to a single tracemalloc call, excluding native device memory.
