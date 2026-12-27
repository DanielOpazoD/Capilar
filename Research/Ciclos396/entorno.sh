cap396="$PWD"
cd ../Ciclos390 || return 1
. ./entorno.sh || return 1
cd "$cap396" || return 1
export PYTHONPATH="$cap396:$PYTHONPATH"
export U="$cap396/../../build/ciclos396"
