#!/bin/sh
# The tables behind the public figures, for the list of M3
# (../../PLAN_RELEASE_1.6.md, "M3, the public figures V1 can move"): every
# command whose records the documents quote, run once with the recorder of
# tables/ (each fit cut to one generation, the islands in sequence), on the
# wheel of 1.6.0 with the packages of the scripts (/venv16rx), from a copy of
# the commit given without the package beside it, with the data cache of the
# campaigns. The commands are those of the M3 of 1.4
# (../../../results_1.4/release/m3/m3_driver.sh and
# ../../../release_claims/run_claims.py), the examples of the pages, and every
# notebook, run as the script of its code cells (nb_script.py). Started after
# M2, alone on the machine. No figure is read from these runs: tables.jsonl
# holds one line per fit (the table the seed finders receive) and one per
# action of V1; record_tables.log the commands, their times and exit codes.
#   sh record_tables.sh <commit>
C=$1
D=$(cd "$(dirname "$0")" && pwd)
W=/home/user/rel16_m3_tables/work
O=/home/user/rel16_m3_tables/out
PY=/venv16rx/bin/python
rm -rf /home/user/rel16_m3_tables && mkdir -p $W $O/out $O/run $O/scripts
(cd /home/user/gp-elite && git archive $C benchmarks examples docs README.md README.fr.md GP_ELITE_demo.ipynb) | tar -x -C $W
mkdir -p $W/benchmarks/_pmlb_cache && cp /home/user/rel14_m2_run/benchmarks/_pmlb_cache/* $W/benchmarks/_pmlb_cache/
[ -e $W/gp_elite ] && { echo "a package beside the scripts: stop"; exit 1; }
L=$O/record_tables.log
echo "--- start $(date -u +%Y-%m-%dT%H:%M:%S), copy of $C, kernel $(uname -r), load $(cut -d' ' -f1-3 /proc/loadavg)" > $L
(cd /tmp && $PY -c "import gp_elite; print('gp_elite', gp_elite.__version__, gp_elite.__file__)") >> $L

# run <label> <cwd> <stdin file or -> <command...>
run() {
  label=$1; cwd=$2; input=$3; shift 3
  mkdir -p "$cwd"
  t0=$(date +%s)
  if [ "$input" = "-" ]; then input=/dev/null; fi
  (cd "$cwd" && env PYTHONPATH=$D/tables M3_TABLES_LOG=$O/tables.jsonl M3_TABLES_LABEL=$label \
     M3_PMLB_CACHE=$W/benchmarks/_pmlb_cache PYTHONHASHSEED=0 PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg \
     timeout 1800 "$@" < "$input" > $O/out/$label.txt 2>&1)
  echo "$label: exit $?, $(( $(date +%s) - t0 )) s" >> $L
}

B=$W/benchmarks
E=$W/examples
R=$O/run
run feynman15 $R/feynman15 - $PY $B/feynman_bench.py 0 15
run feynman15_none $R/feynman15_none - $PY $B/feynman_bench.py 12 15 --normalize none
run duel $R/duel - $PY $B/duel.py 0 15
run mystery_constant $R/mystery_constant - $PY $B/test_constante_mystere.py
run robust_example $R/robust_example - $PY $E/robust_regression.py
run kepler_demo $R/kepler_demo - $PY $E/kepler_demo.py
run kepler_plot $R/kepler_plot - $PY $E/kepler_plot.py
run kepler_gif $R/kepler_gif - $PY $E/kepler_gif.py
run battery $R/battery - $PY $E/battery_soh.py
$PY $D/nb_script.py block $W/README.md "![GP_ELITE rediscovers" $O/scripts/readme_kepler.py
$PY $D/nb_script.py block $W/README.fr.md "![GP_ELITE redécouvre" $O/scripts/readme_fr_kepler.py
$PY $D/nb_script.py block $W/docs/usage.md "### Programmatically" $O/scripts/usage_example.py
$PY $D/nb_script.py block $W/docs/fr/utilisation.md "### Par programmation" $O/scripts/usage_fr_example.py
for s in readme_kepler readme_fr_kepler usage_example usage_fr_example; do
  run $s $R/$s - $PY $O/scripts/$s.py
done
$PY -c "
import numpy as np
rng = np.random.RandomState(0)
x = rng.uniform(0.01, 0.10, 150)
open('$O/scripts/hooke.csv', 'w').write('elongation,force\n' + '\n'.join('%.6f,%.6f' % (a, 250.0 * a) for a in x) + '\n')
open('$O/scripts/console_hooke.in', 'w').write('6\n$O/scripts/hooke.csv\n\n\n\n\nm\nN\ny\n\n\n')
"
run console_hooke $R/console_hooke $O/scripts/console_hooke.in $PY -c "from gp_elite.cli import main; main()"
run formula_fuzz $R/formula_fuzz - $PY $B/formula_fuzz.py
run pools $R/pools - $PY $B/pools_check.py
for s in kepler30 hooke coulomb torque optionB tp nikuradse; do
  run snippet_$s $R/snippet_$s - $PY $B/notebook_claims.py $s
done
run robustness $R/robustness - $PY $B/robustness_check.py --out $R/robustness/robustness_check.jsonl
run scale $R/scale - $PY $B/scale_check.py
run small_data $R/small_data - $PY $B/small_data_check.py --arm F --out $R/small_data/small_data.jsonl
run bad_inputs $R/bad_inputs - $PY $B/bad_input_check.py
run nikuradse_full $R/nikuradse_full - $PY $B/real_nikuradse.py
run ab_ood $R/ab_ood - $PY $B/ab_ood.py --out $R/ab_ood/units_ab_ood.jsonl
run units15 $R/units15 - $PY $B/feynman_units.py --out $R/units15/feynman15_units.jsonl
run scaling $R/scaling - $PY $B/feynman_scaling.py --out $R/scaling/scaling.jsonl
run time_limit $R/time_limit - $PY $B/time_limit_check.py
run case_kepler $R/case_kepler - $PY $B/case_studies.py kepler
run case_hubble $R/case_hubble - $PY $B/case_studies.py hubble
run case_nikuradse $R/case_nikuradse - $PY $B/case_studies.py nikuradse $R/case_nikuradse/out
run kepler_minmax $R/kepler_minmax - $PY $B/results_0.9/phase5/mechanics/kepler_minmax_check.py
run deduced_constant $R/deduced_constant - $PY $B/release_claims/deduced_constant_check.py
for nb in GP_ELITE_demo.ipynb examples/quickstart.ipynb examples/quickstart.fr.ipynb \
          examples/tp_six_lois.ipynb examples/tp_regression_symbolique.ipynb \
          examples/case_studies/kepler_units.ipynb examples/case_studies/kepler_units.fr.ipynb \
          examples/case_studies/hubble_1929.ipynb examples/case_studies/hubble_1929.fr.ipynb \
          examples/case_studies/nikuradse_full.ipynb examples/case_studies/nikuradse_full.fr.ipynb; do
  s=nb_$(basename $nb .ipynb | tr '.' '_')
  $PY $D/nb_script.py notebook $W/$nb $O/scripts/$s.py
  run $s $W/$(dirname $nb) - $PY $O/scripts/$s.py
done
echo "--- end $(date -u +%Y-%m-%dT%H:%M:%S), $(grep -c '"event": "table"' $O/tables.jsonl) fits, $(grep -c '"event": "v1_acts"' $O/tables.jsonl) actions of V1" >> $L
rm -rf $D/tables_record && mkdir -p $D/tables_record && cp $O/tables.jsonl $L $D/tables_record/ \
  && cp -r $O/out $D/tables_record/outputs_cut_to_one_generation
