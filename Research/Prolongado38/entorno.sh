# Cargar desde Research/Prolongado38
prolongado="$PWD"
cd ../Lentos37 || return 1
. ./entorno.sh
cd "$prolongado" || return 1
export PYTHONPATH="$prolongado:$PYTHONPATH"
work="$base/r38"
