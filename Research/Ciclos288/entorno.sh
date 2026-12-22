# Cargar desde Research/Ciclos288 con bash o zsh.
cap288="$PWD"
cd ../Ciclos282 || return 1
. ./entorno.sh || return 1
cd "$cap288" || return 1
export P="${CAPILAR_PYTHON:-$cap288/../../build/r63/verificar/.venv/bin/python}"
export PYTHONPATH="$cap288:$PYTHONPATH"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 MKL_NUM_THREADS=1
if [ ! -x "$P" ]; then
    echo "Indica el Python científico en CAPILAR_PYTHON" >&2
    return 1
fi
