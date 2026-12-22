# Cargar desde Research/Ciclos252.
m252="$PWD"
cd ../Ciclos246 || return 1
. ./entorno.sh || return 1
cd "$m252" || return 1
export PYTHONPATH="$m252:$PYTHONPATH"
