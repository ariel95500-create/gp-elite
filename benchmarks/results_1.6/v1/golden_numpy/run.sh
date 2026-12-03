#!/bin/sh
# Why test_v1_unchanged_below_the_limits_the_finders_return_what_1_5_1_returns
# failed in the CI of dec0ab5 under NumPy 2.5.5 (Python 3.12 and later), and
# whether its correction holds. Written before it runs.
#   1. The outputs of the four seed finders on the three small tables of the
#      test, with 1.5.1 (the wheel published on PyPI) and with V1 (dec0ab5),
#      under NumPy 2.4.6 (/venv151p) and NumPy 2.5.5 (a fresh environment,
#      Python 3.12), each in nine settings of the processor: this machine's
#      default, six kernels of OpenBLAS (OPENBLAS_CORETYPE), and two with the
#      AVX-512 paths of NumPy turned off (NPY_DISABLE_CPU_FEATURES), the
#      second also without AVX2 and FMA3. Then summary.py.
#   2. The corrected test file (the working tree's) in each setting, under
#      both NumPy, with V1 (the working tree's gp_elite) and with 1.5.1
#      (where the tests of V1 must fail and the others pass).
# Each run in its own process, PYTHONHASHSEED=0, one BLAS thread, at the
# lowest priority (the campaign of V1 runs beside); not under python -I, which
# would ignore PYTHONPATH and PYTHONHASHSEED.
#   sh run.sh > run.txt 2>&1
R=/home/user/gp-elite/benchmarks/results_1.6/v1/golden_numpy
S=/tmp/claude-0/-home-user/bc0c332b-bd15-5108-8e98-a0d2a0e03650/scratchpad/golden_numpy
W=/home/user/release_151/gp_elite-1.5.1-py3-none-any.whl
rm -rf $S && mkdir -p $S/v151 $S/v16 $S/newtest
cd /home/user/gp-elite || exit 1
echo "run.sh, $(date -u +%Y-%m-%dT%H:%M:%SZ), HEAD $(git rev-parse --short HEAD), $(lscpu | grep 'Model name' | sed 's/  */ /g')"
echo "1.5.1: $W, sha256 $(sha256sum $W | cut -c1-64)"
/venv151p/bin/python -I -c "import zipfile, sys; zipfile.ZipFile(sys.argv[1]).extractall(sys.argv[2])" $W $S/v151
git archive dec0ab5 gp_elite tests | tar -x -C $S/v16
cp tests/test_v1_columns.py $S/newtest/
echo "V1: dec0ab5; its gp_elite/ equal to the working tree's: $(git diff --quiet dec0ab5 -- gp_elite && echo yes || echo NO)"
nice -n 19 uv venv -q --python /usr/bin/python3.12 $S/venv
nice -n 19 uv pip install -q --python $S/venv/bin/python numpy==2.5.5 pytest
for P in /venv151p/bin/python $S/venv/bin/python; do
  echo "$P: Python $($P -I -c 'import sys; print(sys.version.split()[0])'), NumPy $($P -I -c 'import numpy; print(numpy.__version__)'), pytest $($P -I -c 'import pytest; print(pytest.__version__)')"
done
SETTINGS="default
OPENBLAS_CORETYPE=Haswell
OPENBLAS_CORETYPE=Sandybridge
OPENBLAS_CORETYPE=Nehalem
OPENBLAS_CORETYPE=Prescott
OPENBLAS_CORETYPE=Zen
OPENBLAS_CORETYPE=SkylakeX
NPY_DISABLE_CPU_FEATURES=AVX512F,AVX512_SKX,AVX512_CLX,AVX512_CNL,AVX512_ICL,AVX512_SPR
NPY_DISABLE_CPU_FEATURES=AVX512F,AVX512_SKX,AVX512_CLX,AVX512_CNL,AVX512_ICL,AVX512_SPR,AVX2,FMA3,OPENBLAS_CORETYPE=Sandybridge"
rm -f $R/outputs.jsonl
echo
echo "1. the outputs"
for P in /venv151p/bin/python $S/venv/bin/python; do
  echo "$SETTINGS" | while read -r SET; do
    case "$SET" in
      default) E="" ;;
      *,OPENBLAS_CORETYPE=*) E="${SET%%,OPENBLAS_CORETYPE=*} OPENBLAS_CORETYPE=${SET##*OPENBLAS_CORETYPE=}" ;;
      *) E="$SET" ;;
    esac
    for EN in 1.5.1:v151 V1:v16; do
      (cd /tmp && env $E PYTHONHASHSEED=0 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
        PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=$S/${EN##*:} nice -n 19 $P $R/outputs.py \
        $S/v16/tests ${EN%%:*} "$SET" >> $R/outputs.jsonl 2> $S/err.txt) || { echo "FAILED: $P $SET ${EN%%:*}"; tail -3 $S/err.txt; }
    done
  done
done
python3 -I $R/summary.py $S/v16/tests/test_v1_columns.py $R/outputs.jsonl
echo
echo "2. the corrected test file ($(sha256sum tests/test_v1_columns.py | cut -c1-16)), in each setting"
for P in /venv151p/bin/python $S/venv/bin/python; do
  echo "$SETTINGS" | while read -r SET; do
    case "$SET" in
      default) E="" ;;
      *,OPENBLAS_CORETYPE=*) E="${SET%%,OPENBLAS_CORETYPE=*} OPENBLAS_CORETYPE=${SET##*OPENBLAS_CORETYPE=}" ;;
      *) E="$SET" ;;
    esac
    for EN in V1:/home/user/gp-elite 1.5.1:$S/v151; do
      OUT=$(cd $S/newtest && env $E PYTHONHASHSEED=0 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
        PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=${EN#*:} nice -n 19 $P -m pytest -q -p no:cacheprovider \
        -c /dev/null --rootdir=$S/newtest test_v1_columns.py 2>&1)
      FILE=$(cd $S/newtest && PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=${EN#*:} $P -c "import gp_elite; print(gp_elite.__file__)")
      echo "NumPy $($P -I -c 'import numpy; print(numpy.__version__)') | $SET | ${EN%%:*} ($FILE) | $(echo "$OUT" | tail -1)"
      echo "$OUT" | grep "^FAILED" | sed 's/^/      /'
    done
  done
done
echo
echo "end $(date -u +%Y-%m-%dT%H:%M:%SZ)"
