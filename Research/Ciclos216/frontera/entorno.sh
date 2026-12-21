# Desde Research/Ciclos216/frontera
fr218="$PWD"
cd ../../Ciclos210/frontera || return 1
. ./entorno.sh || return 1
cd "$fr218" || return 1
export PYTHONPATH="$fr218:$PYTHONPATH"
