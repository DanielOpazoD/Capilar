t79="$PWD"
cd ../Observacion78 || return 1
. ./entorno.sh || return 1
cd "$t79" || return 1
export PYTHONPATH="$t79:$PYTHONPATH"
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1
