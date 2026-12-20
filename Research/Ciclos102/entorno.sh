base102="$PWD"
cd ../Ciclos96 || return 1
. ./entorno.sh || return 1
cd "$base102" || return 1
export PYTHONPATH="$base102:$base102/../Ciclos96:$PYTHONPATH"
