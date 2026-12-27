# Cargar desde Research/Ciclos300 con bash o zsh.
cap300="$PWD"
cd ../Ciclos294 || return 1
. ./entorno.sh || return 1
cd "$cap300" || return 1
export P="${CAPILAR_PYTHON:-$cap300/../../build/r63/verificar/.venv/bin/python}"
export PYTHONPATH="$cap300:$PYTHONPATH"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 MKL_NUM_THREADS=1
if [ ! -x "$P" ]; then
    echo "Indica el Python científico en CAPILAR_PYTHON" >&2
    return 1
fi
