# Ejecutar en Research/Ciclos324.
cap324="$PWD"
cd ../Ciclos318 || return 1
. ./entorno.sh || return 1
cd "$cap324" || return 1
export cap324
export PYTHONPATH="$cap324:$PYTHONPATH"
