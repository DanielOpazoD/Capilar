base168="$PWD"
cd ../Ciclos162 || return 1
. ./entorno.sh || return 1
cd "$base168" || return 1
export PYTHONPATH="$base168:$PYTHONPATH"
