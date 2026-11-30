#!/bin/sh
# The total time of the 13 configurations of A1 (speed_equivalence.py, one
# run of each, which no criterion uses) is 22.3 s for 1.5.0 from PyPI and
# 27.0 s for the wheel in M1_C2.txt, the difference in E_minmax, I_sklearn
# and L_standard, which import parts of scikit-learn inside the time they
# measure (gp_elite/data.py, gp_elite/sklearn_api.py). speed_equivalence.py
# runs each configuration with PYTHONDONTWRITEBYTECODE=1, and the
# environment of the wheel was new, where that of 1.5.0 had compiled the
# bytecode of scikit-learn and SciPy at 09:45 (the dates of their .pyc).
# Whether the difference follows the engine or that bytecode: for each
# engine a new environment (uv, the packages of /venv15p, no bytecode
# compiled at the install); the 13 configurations twice in it, as
# run_a1.sh runs them; then the three imports of these configurations in a
# process that writes the bytecode; then the 13 configurations a third
# time. The two engines one after the other at each step, alone on the
# machine. Writes first_runs.txt.
#   sh first_runs.sh <dist folder>
DIST=$1
R=/home/user/gp-elite/benchmarks/results_1.5.1/release/candidate2
B=/home/user/gp-elite/benchmarks
S=/tmp/claude-0/-home-user/bc0c332b-bd15-5108-8e98-a0d2a0e03650/scratchpad/first_runs
W=$(ls $DIST/gp_elite-1.5.1-py3-none-any.whl)
rm -rf $S && mkdir -p $S
uv pip freeze --python /venv15p/bin/python | grep -v "^gp-elite" > $S/req.txt
for e in 150 151; do
  uv venv -q --python /usr/bin/python3.11 $S/venv$e
  uv pip install -q --python $S/venv$e/bin/python -r $S/req.txt
done
uv pip install -q --python $S/venv150/bin/python --no-deps gp-elite==1.5.0
uv pip install -q --python $S/venv151/bin/python --no-deps $W
export PYTHONHASHSEED=0 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
unset PYTHONPATH PYTHONDONTWRITEBYTECODE
pycs() {
  for e in 150 151; do
    L=$S/venv$e/lib/python3.11/site-packages
    printf '  %s: .pyc of scikit-learn %s, of SciPy %s, of gp_elite %s\n' $e \
      $(find $L/sklearn -name '*.pyc' | wc -l) $(find $L/scipy -name '*.pyc' | wc -l) \
      $(find $L/gp_elite -name '*.pyc' | wc -l)
  done
}
{
  echo "first_runs.sh, $(date -u +%Y-%m-%dT%H:%M), load before: $(cut -d' ' -f1-3 /proc/loadavg)"
  for e in 150 151; do
    echo "  $e: $($S/venv$e/bin/python -I -c 'import gp_elite; print(gp_elite.__version__, gp_elite.__file__)')"
  done
  echo "the new environments:"; pycs
} > $R/first_runs.txt
cd /tmp || exit 1
for n in 1 2; do
  for e in 150 151; do
    $S/venv$e/bin/python $B/speed_equivalence.py run $S/run${e}_$n > $S/run${e}_$n.log 2>&1
  done
done
{ echo "after runs 1 and 2:"; pycs; } >> $R/first_runs.txt
for e in 150 151; do
  $S/venv$e/bin/python -c "import gp_elite, sklearn.preprocessing, sklearn.base, sklearn.utils.validation"
done
{ echo "after the imports:"; pycs; } >> $R/first_runs.txt
for e in 150 151; do
  $S/venv$e/bin/python $B/speed_equivalence.py run $S/run${e}_3 > $S/run${e}_3.log 2>&1
done
python3 -I - $S >> $R/first_runs.txt <<'PY'
import json, os, sys
s = sys.argv[1]
runs = ["run150_1", "run151_1", "run150_2", "run151_2", "run150_3", "run151_3"]
names = sorted(f[:-5] for f in os.listdir(os.path.join(s, runs[0])) if f.endswith(".json"))
rec = {r: {n: json.load(open(os.path.join(s, r, n + ".json"))) for n in names} for r in runs}
print("time_s, in the order of the runs")
print("%-12s %s" % ("", " ".join("%9s" % r for r in runs)))
for n in names:
    print("%-12s %s" % (n, " ".join("%9.2f" % rec[r][n]["time_s"] for r in runs)))
print("%-12s %s" % ("total", " ".join("%9.1f" % sum(rec[r][n]["time_s"] for n in names) for r in runs)))
same = all({k: v for k, v in rec[r][n].items() if k != "time_s"} ==
           {k: v for k, v in rec[runs[0]][n].items() if k != "time_s"}
           for r in runs for n in names)
print("the models of the six runs, every field but the time:", "identical" if same else "DIFFERENT")
PY
echo "load after: $(cut -d' ' -f1-3 /proc/loadavg), $(date -u +%H:%M)" >> $R/first_runs.txt
