color68="$PWD"
cd ../Zonas67 || return 1
. ./entorno.sh || return 1
cd "$color68" || return 1
export PYTHONPATH="$color68:$PYTHONPATH" PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
