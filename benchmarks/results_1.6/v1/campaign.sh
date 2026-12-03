#!/bin/sh
# The campaign of V1 (../PLAN.md, "Campaign V1 (decides)"), or its
# confirmation. A is 1.5.1 from PyPI (/venv151p). B is the wheel of the
# candidate (the commit given), built with uv build from a clean export (git
# archive) and installed alone (--no-deps) in a fresh environment (/venv16v1)
# with the packages of /venv14p, as /venv151p has them. The two run paired,
# two jobs at a time, the engines of a job started together:
#   campaign      Dvar and k20u (../var_bench.py run-paired, cells k5, k10,
#                 k20 and k20u, seeds 0 to 4, draw 0), then Dreal
#                 (../../phase1_bench.py run-paired, kinds real and realraw);
#                 then read_campaign.py
#   confirmation  cells k10 and k20, seed 0, draws 1 to 4, on the same B
#                 (not built again); then read_campaign.py
#   sh campaign.sh campaign <commit>
#   sh campaign.sh confirmation <commit>
WHAT=$1
C=$2
R=/home/user/gp-elite/benchmarks/results_1.6/v1/campaign
S=/tmp/claude-0/-home-user/bc0c332b-bd15-5108-8e98-a0d2a0e03650/scratchpad/v1build
mkdir -p $R
cd /home/user/gp-elite || exit 1
if [ "$WHAT" = campaign ]; then
  rm -rf $S && mkdir -p $S/src && git archive $C | tar -x -C $S/src
  (cd $S/src && uv build -q --wheel > $S/build.log 2>&1)
  W=$(ls $S/src/dist/gp_elite-*.whl)
  /venv14p/bin/python -m pip freeze 2>/dev/null | grep -v "^gp-elite" > $S/req14p.txt
  rm -rf /venv16v1 && uv venv -q --python /usr/bin/python3.11 /venv16v1
  uv pip install -q --python /venv16v1/bin/python -r $S/req14p.txt
  uv pip install -q --python /venv16v1/bin/python --no-deps $W
  {
    echo "campaign of V1, commit $C, $(date -u +%Y-%m-%dT%H:%M:%SZ), $(lscpu | grep 'Model name' | sed 's/  */ /g'), $(nproc) cores, load $(cut -d' ' -f1-3 /proc/loadavg)"
    echo "B, the wheel: $(basename $W), sha256 $(sha256sum $W | cut -c1-64)"
    /venv16v1/bin/python - "$W" "$C" <<'PY'
import subprocess, sys, zipfile
whl, commit = sys.argv[1], sys.argv[2]
z = zipfile.ZipFile(whl)
names = sorted(n for n in z.namelist() if n.startswith("gp_elite/"))
same = sum(z.read(n) == subprocess.run(["git", "-C", "/home/user/gp-elite", "show",
                                        "%s:%s" % (commit, n)], capture_output=True).stdout
           for n in names)
print("B, the files of gp_elite/ in the wheel: %d, %d equal to those of %s" % (len(names), same, commit))
PY
    /venv151p/bin/python -I -c "import gp_elite, numpy; print('A', gp_elite.__version__, gp_elite.__file__, 'numpy', numpy.__version__)"
    /venv16v1/bin/python -I -c "import gp_elite, numpy; print('B', gp_elite.__version__, gp_elite.__file__, 'numpy', numpy.__version__)"
  } > $R/campaign.log
  /venv151p/bin/python -I benchmarks/results_1.6/var_bench.py run-paired \
    --python /venv151p/bin/python --out $R/dvar_A.jsonl \
    --python /venv16v1/bin/python --out $R/dvar_B.jsonl \
    --cells k5,k10,k20,k20u --pairs 2 >> $R/campaign.log 2>&1
  echo "Dvar and k20u done $(date -u +%Y-%m-%dT%H:%M:%SZ), load $(cut -d' ' -f1-3 /proc/loadavg)" >> $R/campaign.log
  /venv151p/bin/python benchmarks/phase1_bench.py run-paired \
    --python /venv151p/bin/python --out $R/dreal_A.jsonl \
    --python /venv16v1/bin/python --out $R/dreal_B.jsonl \
    --kinds real,realraw --pairs 2 >> $R/campaign.log 2>&1
  echo "Dreal done, end $(date -u +%Y-%m-%dT%H:%M:%SZ), load $(cut -d' ' -f1-3 /proc/loadavg)" >> $R/campaign.log
  python3 -I benchmarks/results_1.6/v1/read_campaign.py campaign $R/dvar_A.jsonl $R/dvar_B.jsonl \
    $R/dreal_A.jsonl $R/dreal_B.jsonl > $R/reading.txt 2>&1
elif [ "$WHAT" = confirmation ]; then
  echo "confirmation of V1, commit $C (B as built for the campaign), $(date -u +%Y-%m-%dT%H:%M:%SZ), load $(cut -d' ' -f1-3 /proc/loadavg)" > $R/confirmation.log
  /venv151p/bin/python -I benchmarks/results_1.6/var_bench.py run-paired \
    --python /venv151p/bin/python --out $R/conf_A.jsonl \
    --python /venv16v1/bin/python --out $R/conf_B.jsonl \
    --cells k10,k20 --seeds 0 --draws 1,2,3,4 --pairs 2 >> $R/confirmation.log 2>&1
  echo "end $(date -u +%Y-%m-%dT%H:%M:%SZ), load $(cut -d' ' -f1-3 /proc/loadavg)" >> $R/confirmation.log
  python3 -I benchmarks/results_1.6/v1/read_campaign.py confirmation $R/conf_A.jsonl \
    $R/conf_B.jsonl > $R/reading_confirmation.txt 2>&1
fi
