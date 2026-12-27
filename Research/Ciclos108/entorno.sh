base108="$PWD"
cd ../Ciclos102 || return 1
. ./entorno.sh || return 1
cd "$base108" || return 1
export PYTHONPATH="$base108:$base108/../Ciclos102:$PYTHONPATH"
