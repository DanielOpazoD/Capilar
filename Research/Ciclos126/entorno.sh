base126="$PWD"
cd ../Ciclos120 || return 1
. ./entorno.sh || return 1
cd "$base126" || return 1
export PYTHONPATH="$base126:$PYTHONPATH"
