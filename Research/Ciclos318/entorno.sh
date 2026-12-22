# Ejecutar en Research/Ciclos318.
cap318="$PWD"
cd ../Ciclos312 || return 1
. ./entorno.sh || return 1
cd "$cap318" || return 1
export PYTHONPATH="$cap318:$PYTHONPATH"
