# Cargar desde Research/Ciclos258.
m258="$PWD"
cd ../Ciclos252 || return 1
. ./entorno.sh || return 1
cd "$m258" || return 1
export PYTHONPATH="$m258:$PYTHONPATH"
