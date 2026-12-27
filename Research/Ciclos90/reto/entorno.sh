reto90="$PWD"
cd ../simulador || return 1
. ./entorno.sh || return 1
cd "$reto90" || return 1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
