incertidumbre70="$PWD"
cd ../Reposo69 || return 1
. ./entorno.sh || return 1
cd "$incertidumbre70" || return 1
export PYTHONPATH="$incertidumbre70:$PYTHONPATH" PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
