secuencias61="$PWD"
cd ../Trayectorias60 || return 1
. ./entorno.sh || return 1
cd "$secuencias61" || return 1
export PYTHONPATH="$secuencias61:$secuencias61/../Nube60:$PYTHONPATH" PYTHONDONTWRITEBYTECODE=1
export OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1
work="$base/r61"
