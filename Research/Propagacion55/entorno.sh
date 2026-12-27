propagacion55="$PWD"
cd ../Eleccion54 || return 1
. ./entorno.sh
cd "$propagacion55" || return 1
export PYTHONPATH="$propagacion55:$PYTHONPATH" PYTHONDONTWRITEBYTECODE=1
work="$base/r55"
