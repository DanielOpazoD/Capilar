# Desde Research/Pausas42
pausas42="$PWD"
cd ../Color41 || return 1
. ./entorno.sh
cd "$pausas42" || return 1
export PYTHONPATH="$pausas42:$PYTHONPATH" PYTHONDONTWRITEBYTECODE=1
work="$base/r42"
