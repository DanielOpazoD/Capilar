# Cargar desde Research/Estados40.
estados="$PWD"
cd ../Anclaje39 || return 1
. ./entorno.sh
cd "$estados" || return 1
export PYTHONPATH="$estados:$PYTHONPATH" PYTHONDONTWRITEBYTECODE=1
work="$base/r40"
