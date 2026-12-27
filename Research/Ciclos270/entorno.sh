# Cargar desde Research/Ciclos270.
m270="$PWD"
cd ../Ciclos264 || return 1
. ./entorno.sh || return 1
cd "$m270" || return 1
export PYTHONPATH="$m270:$PYTHONPATH"
