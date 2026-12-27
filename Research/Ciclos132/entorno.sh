base132="$PWD"
cd ../Ciclos126 || return 1
. ./entorno.sh || return 1
cd "$base132" || return 1
export PYTHONPATH="$base132:$PYTHONPATH"
