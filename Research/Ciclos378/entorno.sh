cap378="$PWD"
cd ../Ciclos372 || return 1
. ./entorno.sh || return 1
cd "$cap378" || return 1
export PYTHONPATH="$cap378:$PYTHONPATH"
export Y="$cap378/../../build/ciclos378"
