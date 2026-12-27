base162="$PWD"
cd ../Ciclos156 || return 1
. ./entorno.sh || return 1
cd "$base162" || return 1
export PYTHONPATH="$base162:$PYTHONPATH"
