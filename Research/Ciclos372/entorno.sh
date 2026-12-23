cap372="$PWD"
cd ../Ciclos366 || return 1
. ./entorno.sh || return 1
cd "$cap372" || return 1
export PYTHONPATH="$cap372:$PYTHONPATH"
export W="$cap372/../../build/ciclos372"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
