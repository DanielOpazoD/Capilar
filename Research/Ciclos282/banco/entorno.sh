B="$(pwd)"
D="$(cd ../../Ciclos168 && pwd)"
R="$(cd ../../.. && pwd)"
W="$R/build/ciclos282/banco"
P="${P:-$R/build/r63/verificar/.venv/bin/python}"
mkdir -p "$W"
cd "$D"; . ./entorno.sh
cd "$D/simulador"; . ./entorno.sh
cd "$D/reto"; . ./entorno.sh
cd "$B"
export PYTHONPATH="$B:$D/simulador:$D/reto:$PYTHONPATH"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
export P W D R B

export HIST239="$R/Research/Ciclos234/banco"
export PYTHONPATH="$B:$D:$HIST239:$PYTHONPATH"

export HIST245="$R/Research/Ciclos240/banco"
export PYTHONPATH="$PYTHONPATH:$HIST245"
export HIST251="$R/Research/Ciclos246/banco"
export PYTHONPATH="$PYTHONPATH:$HIST251"

export HIST257="$R/Research/Ciclos252/banco"
export PYTHONPATH="$PYTHONPATH:$HIST257"

export HIST263="$R/Research/Ciclos258/banco"
export PYTHONPATH="$PYTHONPATH:$HIST263"

export HIST269="$R/Research/Ciclos264/banco"
export PYTHONPATH="$PYTHONPATH:$HIST269"

export HIST275="$R/Research/Ciclos270/banco"
export PYTHONPATH="$PYTHONPATH:$HIST275"
export VECLIB_MAXIMUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1

export HIST281="$R/Research/Ciclos276/banco"
export PYTHONPATH="$PYTHONPATH:$HIST281"
