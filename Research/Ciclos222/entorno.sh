# Cargar desde Research/Ciclos222 con . ./entorno.sh
base222="$PWD"
cd ../Ciclos168 || return 1
. ./entorno.sh || return 1
cd "$base222" || return 1
export PYTHONPATH="$base222:$base222/../Ciclos216:$base222/../Ciclos210:$base222/../Ciclos204:$base222/../Ciclos198:$base222/../Ciclos192:$base222/../Ciclos186:$base222/../Ciclos180:$base222/../Ciclos174:$PYTHONPATH"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
