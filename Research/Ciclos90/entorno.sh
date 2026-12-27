z90="$PWD"
cd ../Ciclos84 || return 1
. ./entorno.sh || return 1
cd "$z90" || return 1
export PYTHONPATH="$z90:$PYTHONPATH" OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
