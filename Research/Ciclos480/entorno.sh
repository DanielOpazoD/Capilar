cap480="$PWD"
cd ../Ciclos474 || return 1
. ./entorno.sh || return 1
cd "$cap480" || return 1
export PYTHONPATH="$cap480:$PYTHONPATH"
export Z14="$cap480/../../build/ciclos480"
