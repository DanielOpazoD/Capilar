# Cargar desde Research/Ciclos240.
m240="$PWD"
cd ../Ciclos234 || return 1
. ./entorno.sh || return 1
cd "$m240" || return 1
export PYTHONPATH="$m240:$PYTHONPATH"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
