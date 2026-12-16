# Cargar desde Research/Tejido35
tejido="$PWD"
cd ../Espacio34 || return 1
. ./entorno.sh
cd "$tejido" || return 1
export PYTHONPATH="$tejido:$PYTHONPATH"
work="$base/r35"
