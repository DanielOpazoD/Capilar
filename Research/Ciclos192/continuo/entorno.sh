# Desde Research/Ciclos192/continuo
c192="$PWD"
c168="$(cd ../../Ciclos168 && pwd)"
cd "$c168" || return 1
. ./entorno.sh || return 1
cd "$c168/simulador" || return 1
. ./entorno.sh || return 1
cd "$c168/reto" || return 1
. ./entorno.sh || return 1
cd "$c192" || return 1
export PYTHONPATH="$c192:$c192/../../Ciclos186:$c192/../../Ciclos180:$c192/../../Ciclos174:$c168/simulador:$c168/reto:$PYTHONPATH"
export P="${P:-$c192/../../../build/r63/verificar/.venv/bin/python}"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
unset DEVICE67
