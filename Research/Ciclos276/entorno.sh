# Cargar desde Research/Ciclos276.
m276="$PWD"
cd ../Ciclos270 || return 1
. ./entorno.sh || return 1
cd "$m276" || return 1
export PYTHONPATH="$m276:$PYTHONPATH"
