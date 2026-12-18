zonas67="$PWD"
cd ../Capas66 || return 1
. ./entorno.sh || return 1
cd "$zonas67" || return 1
export PYTHONPATH="$zonas67:$PYTHONPATH" PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
