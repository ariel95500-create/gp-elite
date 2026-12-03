#!/bin/bash
# M5, review 2: runs every script of this folder as the review ran them, and
# writes each output next to its script. Python runs from /tmp/m5r2 (outside
# the repository), with PYTHONHASHSEED=0 and one BLAS thread. About 150
# small fits (2-3 generations, 20-60 rows; 4 of them parallel), a few
# minutes on the machine of the review.
set -u
R=/home/user/gp-elite/benchmarks/results_1.5.1/release/m5/review2
mkdir -p /tmp/m5r2 && cd /tmp/m5r2
export PYTHONDONTWRITEBYTECODE=1 PYTHONHASHSEED=0 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
bash $R/s01_identity.sh > $R/s01_identity.txt 2>&1
bash $R/s02_tests.sh > $R/s02_tests.txt 2>&1
/venv151r/bin/python $R/s02_mutants.py > $R/s02_mutants.txt 2>&1
(for v in 15p 151r; do echo "== /venv$v ($(/venv$v/bin/python -c 'import gp_elite;print(gp_elite.__version__)'))"
  /venv$v/bin/python $R/s03_c1_mse_train.py /tmp/m5r2/s03_$v.json; echo; done
 /venv15s/bin/python -I - <<'EOF'
import json
a = json.load(open("/tmp/m5r2/s03_15p.json")); b = json.load(open("/tmp/m5r2/s03_151r.json"))
print("== 1.5.0 against 1.5.1, field by field (every field but mse_train must be equal)")
for ca, cb in zip(a["cases"], b["cases"]):
    diff = [k for k in ca if k not in ("mse_train",) and ca[k] != cb[k]]
    same_model = ca["expression"] == cb["expression"] and ca["size"] == cb["size"]
    print("%-36s model same: %s; other fields differing: %s; mse_train %s -> %s; 1.5.1 equals the independent MSE: %s"
          % (ca["case"], same_model, diff or "none", ca["mse_train"], cb["mse_train"],
             abs(cb["mse_train"] - cb["independent_mse_train"]) <= 1e-12 * max(1.0, abs(cb["independent_mse_train"])) or
             ("(differs: %g vs %g)" % (cb["mse_train"], cb["independent_mse_train"]))))
EOF
) > $R/s03_c1_mse_train.txt 2>&1
bash $R/s04_c2_random_state.sh > $R/s04_c2_random_state.txt 2>&1
(for v in /venv15p /venv151r; do $v/bin/python $R/s05_c3_extrapolate.py; echo; done) > $R/s05_c3_extrapolate.txt 2>&1
/venv15p/bin/python $R/s06_units_eval.py /tmp/m5r2/s06_15p.json
/venv151r/bin/python $R/s06_units_eval.py /tmp/m5r2/s06_151r.json
(echo "== s06_units_eval.py run with /venv15p and /venv151r; corpus of 1-5 tokens + hand-written texts"
 cd $R && /venv15s/bin/python -c "import sys; sys.argv=['x','/tmp/m5r2/s06_15p.json','/tmp/m5r2/s06_151r.json']; import runpy; runpy.run_path('s06_units_compare.py', run_name='__main__')") > $R/s06_units.txt 2>&1
(for v in /venv15p /venv151r; do $v/bin/python $R/s07_c5_dimensions.py; echo; done) > $R/s07_c5_dimensions.txt 2>&1
(for v in /venv15p /venv151r; do $v/bin/python $R/s08_c7_stability.py; echo; done) > $R/s08_c7_stability.txt 2>&1
rm -rf /tmp/m5r2/s09
(for v in 15p 151r; do /venv$v/bin/python $R/s09_c9_console.py /tmp/m5r2/s09/$v; echo; done) > $R/s09_c9_console.txt 2>&1
(for v in 15p 151r; do echo "== /venv$v"; /venv$v/bin/python $R/s10_same_process.py /tmp/m5r2/s10_$v.json; done; echo
 /venv15s/bin/python -I $R/s10_compare.py /tmp/m5r2/s10_15p.json /tmp/m5r2/s10_151r.json) > $R/s10_same_process.txt 2>&1
