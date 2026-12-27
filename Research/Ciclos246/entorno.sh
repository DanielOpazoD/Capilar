# Cargar desde Research/Ciclos246.
m246="$PWD"
cd ../Ciclos240 || return 1
. ./entorno.sh || return 1
cd "$m246" || return 1
export PYTHONPATH="$m246:$PYTHONPATH"
