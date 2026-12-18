contrastes71="$PWD"
cd ../Incertidumbre70 || return 1
. ./entorno.sh || return 1
cd "$contrastes71" || return 1
export PYTHONPATH="$contrastes71:$PYTHONPATH" PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
