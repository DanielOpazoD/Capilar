cap420="$PWD"
cd ../Ciclos414 || return 1
. ./entorno.sh || return 1
cd "$cap420" || return 1
export PYTHONPATH="$cap420:$PYTHONPATH"
export Z="$cap420/../../build/ciclos420"
