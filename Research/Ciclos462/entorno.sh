cap462="$PWD"
cd ../Ciclos456 || return 1
. ./entorno.sh || return 1
cd "$cap462" || return 1
export PYTHONPATH="$cap462:$PYTHONPATH"
export Z11="$cap462/../../build/ciclos462"
