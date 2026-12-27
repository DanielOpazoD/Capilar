# Iniciar desde Research/Ciclos342
cap342="$PWD"
cd ../Ciclos336 || return 1
. ./entorno.sh || return 1
cd "$cap342" || return 1
export PYTHONPATH="$cap342:$PYTHONPATH"
export B="$cap342/../../build/ciclos342"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 MKL_NUM_THREADS=1
export cap342
