s83="$PWD"
cd .. || return 1
. ./entorno.sh || return 1
cd "$s83" || return 1
export PYTHONPATH="$t82/simulador:$PYTHONPATH"
