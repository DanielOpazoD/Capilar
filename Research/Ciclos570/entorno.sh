c570="$PWD"
cd ../Ciclos564 || return 1
. ./entorno.sh || return 1
cd "$c570" || return 1
export PYTHONPATH="$c570:$PYTHONPATH"
export B568="$B" B="$PWD/../../build/ciclos570" N="$PWD/../../build/ciclos570/nube"
export I="$B/ios"
