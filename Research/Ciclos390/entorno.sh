cap390="$PWD"
cd ../Ciclos384 || return 1
. ./entorno.sh || return 1
cd "$cap390" || return 1
export PYTHONPATH="$cap390:$PYTHONPATH"
export Z="$cap390/../../build/ciclos390"
