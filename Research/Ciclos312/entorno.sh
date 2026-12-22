# Ejecutar en Research/Ciclos312.
cap312="$PWD"
cd ../Ciclos306 || return 1
. ./entorno.sh || return 1
cd "$cap312" || return 1
export PYTHONPATH="$cap312:$PYTHONPATH"
