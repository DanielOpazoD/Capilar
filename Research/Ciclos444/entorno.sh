cap444="$PWD"
cd ../Ciclos438 || return 1
. ./entorno.sh || return 1
cd "$cap444" || return 1
export PYTHONPATH="$cap444:$PYTHONPATH"
export Z8="$cap444/../../build/ciclos444"
