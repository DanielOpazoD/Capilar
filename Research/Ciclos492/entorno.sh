cap492="$PWD"
cd ../Ciclos486 || return 1
. ./entorno.sh || return 1
cd "$cap492" || return 1
export PYTHONPATH="$cap492:$PYTHONPATH"
export Z16="$cap492/../../build/ciclos492"
