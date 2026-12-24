cap450="$PWD"
cd ../Ciclos444 || return 1
. ./entorno.sh || return 1
cd "$cap450" || return 1
export PYTHONPATH="$cap450:$PYTHONPATH"
export Z9="$cap450/../../build/ciclos450"
