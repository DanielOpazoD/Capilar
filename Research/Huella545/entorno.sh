cap545="$PWD"
cd ../Ciclos540 || return 1
. ./entorno.sh || return 1
cd "$cap545" || return 1
export PYTHONPATH="$cap545:$PYTHONPATH"
export W="$PWD/../../build/huella545"
