cap408="$PWD"
cd ../Ciclos402 || return 1
. ./entorno.sh || return 1
cd "$cap408" || return 1
export PYTHONPATH="$cap408:$PYTHONPATH"
export W="$cap408/../../build/ciclos408"
