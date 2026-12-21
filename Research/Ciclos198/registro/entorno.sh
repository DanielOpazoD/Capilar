# Cargar desde Research/Ciclos198/registro.
reg198=$PWD
reg168="$(cd ../../Ciclos168 && pwd)"
cd "$reg168" || return 1
. ./entorno.sh || return 1
cd "$reg168/simulador" || return 1
. ./entorno.sh || return 1
cd "$reg168/reto" || return 1
. ./entorno.sh || return 1
cd "$reg198" || return 1
export PYTHONPATH="$reg198:$reg168/simulador:$reg168/reto:$PYTHONPATH"
export P="${P:-$reg198/../../../build/r63/verificar/.venv/bin/python}"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 DEVICE67=cpu
