# Cargar desde Research/Ciclos282.
m282="$PWD"
cd ../Ciclos276 || return 1
. ./entorno.sh || return 1
cd "$m282" || return 1
export PYTHONPATH="$m282:$PYTHONPATH"
