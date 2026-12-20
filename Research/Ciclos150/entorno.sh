base150="$PWD"
cd ../Ciclos144 || return 1
. ./entorno.sh || return 1
cd "$base150" || return 1
export PYTHONPATH="$base150:$PYTHONPATH"
