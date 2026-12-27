# Ejecutar en Research/Ciclos306.
cap306="$PWD"
cd ../Ciclos300 || return 1
. ./entorno.sh || return 1
cd "$cap306" || return 1
export PYTHONPATH="$cap306:$PYTHONPATH"
