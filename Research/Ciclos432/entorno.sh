cap432="$PWD"
cd ../Ciclos426 || return 1
. ./entorno.sh || return 1
cd "$cap432" || return 1
export PYTHONPATH="$cap432:$PYTHONPATH"
export Z6="$cap432/../../build/ciclos432"
