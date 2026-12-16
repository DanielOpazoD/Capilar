# Cargar desde Research/Anclaje39
anclaje="$PWD"
cd ../Prolongado38 || return 1
. ./entorno.sh
cd "$anclaje" || return 1
export PYTHONPATH="$anclaje:$PYTHONPATH" OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
work="$base/r39"
