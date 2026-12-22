# Cargar desde Research/Ciclos264.
m264="$PWD"
cd ../Ciclos258 || return 1
. ./entorno.sh || return 1
cd "$m264" || return 1
export PYTHONPATH="$m264:$PYTHONPATH"
