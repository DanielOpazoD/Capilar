base156="$PWD"
cd ../Ciclos150 || return 1
. ./entorno.sh || return 1
cd "$base156" || return 1
export PYTHONPATH="$base156:$PYTHONPATH"
