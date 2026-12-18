reposo69="$PWD"
cd ../Color68 || return 1
. ./entorno.sh || return 1
cd "$reposo69" || return 1
export PYTHONPATH="$reposo69:$PYTHONPATH" PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
