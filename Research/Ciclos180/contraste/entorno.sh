B="$(pwd)"
D="$(cd ../../Ciclos168 && pwd)"
R="$(cd ../../.. && pwd)"
W="$R/build/ciclos180/contraste"
P="${P:-$R/build/r63/verificar/.venv/bin/python}"
mkdir -p "$W"
cd "$D"; . ./entorno.sh
cd "$D/simulador"; . ./entorno.sh
cd "$D/reto"; . ./entorno.sh
cd "$B"
export PYTHONPATH="$B:$D/simulador:$D/reto:$PYTHONPATH"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
export P W D R B
