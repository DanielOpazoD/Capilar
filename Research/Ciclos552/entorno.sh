cap552="$PWD"
cd ../Ciclos546 || return 1
. ./entorno.sh || return 1
cd "$cap552" || return 1
export PYTHONPATH="$cap552:$PYTHONPATH"
export B556="$PWD/../../build/ciclos552"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
