t81="$PWD"
cd ../Autonomia80 || return 1
. ./entorno.sh || return 1
cd "$t81" || return 1
export PYTHONPATH="$t81:$t80/confirmacion:$PYTHONPATH"
