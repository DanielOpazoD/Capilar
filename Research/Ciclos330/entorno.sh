# Ejecutar desde Research/Ciclos330.
cap330="$PWD"
cd ../Ciclos324 || return 1
. ./entorno.sh || return 1
cd "$cap330" || return 1
export cap330
export PYTHONPATH="$cap330:$PYTHONPATH"
