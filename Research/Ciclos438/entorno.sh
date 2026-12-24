cap438="$PWD"
cd ../Ciclos432 || return 1
. ./entorno.sh || return 1
cd "$cap438" || return 1
export PYTHONPATH="$cap438:$PYTHONPATH"
export Z7="$cap438/../../build/ciclos438"
