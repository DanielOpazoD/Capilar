frontera46="$PWD"
cd ../Umbral45 || return 1
. ./entorno.sh
cd "$frontera46" || return 1
export PYTHONPATH="$frontera46:$PYTHONPATH" PYTHONDONTWRITEBYTECODE=1
work="$base/r46"
