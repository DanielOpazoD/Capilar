cap384="$PWD"
cd ../Ciclos378 || return 1
. ./entorno.sh || return 1
cd "$cap384" || return 1
export PYTHONPATH="$cap384:$PYTHONPATH"
export Y="$cap384/../../build/ciclos384"
export W="$cap384/../../build/ciclos378"
