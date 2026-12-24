cap468="$PWD"
cd ../Ciclos462 || return 1
. ./entorno.sh || return 1
cd "$cap468" || return 1
export PYTHONPATH="$cap468:$PYTHONPATH"
export Z12="$cap468/../../build/ciclos468"
