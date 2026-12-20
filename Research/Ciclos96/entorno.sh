z96="$PWD"
cd ../Ciclos90 || return 1
. ./entorno.sh || return 1
cd "$z96" || return 1
export PYTHONPATH="$z96:$PYTHONPATH" OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
