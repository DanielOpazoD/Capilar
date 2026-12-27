t83="$PWD"
cd ../Invariancia82 || return 1
. ./entorno.sh || return 1
cd "$t83" || return 1
export PYTHONPATH="$t83:$PYTHONPATH" OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
