#!/usr/bin/env bash
# Verify recorded metrics on CPU, without downloading corpora or retraining.
set -euo pipefail
cd "$(dirname "$0")"
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
for d in lm01 lm02 lm03 lm04 lm05 lm06 lm07 lm08 lm09 lm10 lm11 lm12 lm13 lm14 lm15 lm16-20 lm21 lm22 lm23 lm24; do
  (cd "$d"; sha256sum --check <(grep -E '  [[:alnum:]]+\.lean$' lean.log))
done
python lm01/check.py lm01/raw.csv
python lm02/check.py lm02/raw.csv lm02/posthoc.csv
python lm03/check.py lm03/results
python lm04/check.py lm04/raw.csv
python lm05/check.py lm05/results
python lm05/optimal_check.py lm05/results
python lm06/check.py lm06/results
python lm06/check.py lm06/replication
python lm07/check.py lm07/results
python lm07/tail_check.py lm07/results
python lm08/check.py lm08/results
python lm08/check_controls.py lm08/results
python lm08/aligned/check.py lm08/aligned
python lm09/check.py lm09/results
python lm10/check.py lm10/results
(cd lm10 && python graph.py --check)
python lm11/check.py lm11/results.csv lm11/control.csv
python lm12/check.py lm12/results.csv
(cd lm12 && python plot.py --check)
python lm13/selective.py lm13/results.csv lm13/adjacent.csv --check
python lm14/check.py lm14/results
python lm14/plot.py lm14/results --check
python lm15/check.py lm15/results
python lm15/curve.py lm15/results --check
(cd lm16-20 && python plot.py --check)
python lm21/check.py lm21/results
python lm21/plot.py lm21/results --check
python lm22/check.py lm22/results
python lm22/plot.py lm22/results --check
python lm23/check.py lm23/results
python lm23/plot.py lm23/results --check
python lm24/check.py lm24/results.csv
(cd lm25 && sha256sum -c protocol.sha256 && python test_lm25.py && python check.py results)
(cd lm26 && sha256sum -c protocol.sha256 && python check.py results)
