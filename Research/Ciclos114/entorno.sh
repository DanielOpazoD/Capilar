base114="$PWD"
cd ../Ciclos108 || return 1
. ./entorno.sh || return 1
cd "$base114" || return 1
export PYTHONPATH="$base114:$PYTHONPATH"
