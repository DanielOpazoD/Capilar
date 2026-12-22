# Cargar desde Research/Ciclos294 con bash o zsh.
cap294="$PWD"
cd ../Ciclos288 || return 1
. ./entorno.sh || return 1
cd "$cap294" || return 1
export P="${CAPILAR_PYTHON:-$cap294/../../build/r63/verificar/.venv/bin/python}"
export PYTHONPATH="$cap294:$PYTHONPATH"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 MKL_NUM_THREADS=1
if [ ! -x "$P" ]; then
    echo "Indica el Python científico en CAPILAR_PYTHON" >&2
    return 1
fi
