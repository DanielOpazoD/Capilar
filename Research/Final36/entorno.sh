# Cargar desde Research/Final36
cola="$PWD"
cd ../Tejido35 || return 1
. ./entorno.sh
cd "$cola" || return 1
export PYTHONPATH="$cola:$PYTHONPATH" PYTHONDONTWRITEBYTECODE=1
work="$base/r36"
