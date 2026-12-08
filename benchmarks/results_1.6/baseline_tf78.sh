#!/bin/sh
# The baseline of TF78 with added variables (PLAN.md, "The benches"): 1.5.1
# from PyPI (/venv151p), before any change of the engine; the cells tfk10
# and tfk20 of var_bench.py, seed 5, 156 fits, four at a time. Only its
# counts are read (count_cells.py); it never decides.
#   sh baseline_tf78.sh
R=/home/user/gp-elite/benchmarks/results_1.6
cd /home/user/gp-elite || exit 1
{
  echo "start $(date -u +%Y-%m-%dT%H:%M:%SZ), $(lscpu | grep 'Model name' | sed 's/  */ /g'), $(nproc) cores, load $(cut -d' ' -f1-3 /proc/loadavg)"
  /venv151p/bin/python -I -c "import gp_elite, numpy, sys; print('engine', gp_elite.__version__, gp_elite.__file__, 'numpy', numpy.__version__, 'python', sys.version.split()[0])"
} > $R/baseline_tf78.log
/venv151p/bin/python -I benchmarks/results_1.6/var_bench.py run --python /venv151p/bin/python \
  --out $R/baseline_tf78.jsonl --cells tfk10,tfk20 --workers 4 >> $R/baseline_tf78.log 2>&1
echo "end $(date -u +%Y-%m-%dT%H:%M:%SZ), load $(cut -d' ' -f1-3 /proc/loadavg)" >> $R/baseline_tf78.log
