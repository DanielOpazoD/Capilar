t80="$PWD"
cd ../Temporal79 || return 1
. ./entorno.sh || return 1
cd "$t80" || return 1
export PYTHONPATH="$t80:$PYTHONPATH"
