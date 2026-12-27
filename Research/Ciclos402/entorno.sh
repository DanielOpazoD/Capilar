cap402="$PWD"
cd ../Ciclos396 || return 1
. ./entorno.sh || return 1
cd "$cap402" || return 1
export PYTHONPATH="$cap402:$PYTHONPATH"
export V="$cap402/../../build/ciclos402"
