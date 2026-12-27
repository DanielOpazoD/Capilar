replica144="$PWD"
cd .. || return 1
. ./entorno.sh || return 1
cd reto || return 1
. ./entorno.sh || return 1
cd "$replica144" || return 1
export PYTHONPATH="$PWD:$PWD/../simulador:$PWD/../reto:$PYTHONPATH"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
