base144="$PWD"
cd ../Ciclos138 || return 1
. ./entorno.sh || return 1
cd "$base144" || return 1
export PYTHONPATH="$base144:$PYTHONPATH"
