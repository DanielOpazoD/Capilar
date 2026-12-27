capas66="$PWD"
cd ../Hibrido65 || return 1
. ./entorno.sh || return 1
cd "$capas66" || return 1
export PYTHONPATH="$capas66:$PYTHONPATH" PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
