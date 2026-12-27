t82="$PWD"
cd ../Competencia81 || return 1
. ./entorno.sh || return 1
cd "$t82" || return 1
export PYTHONPATH="$t82:$PYTHONPATH" OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
