# Cargar desde Research/Ciclos210/frontera
frontera210="$PWD"
cd ../../Ciclos204/frontera || return 1
. ./entorno.sh || return 1
cd "$frontera210" || return 1
export PYTHONPATH="$frontera210:$PYTHONPATH"
