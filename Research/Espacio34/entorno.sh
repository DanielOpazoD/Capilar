# Cargar desde Research/Espacio34
espacio="$PWD"
cd ../Piloto33 || return 1
. ./entorno.sh
cd "$espacio" || return 1
export PYTHONPATH="$espacio:$PYTHONPATH"
work="$base/r34"
