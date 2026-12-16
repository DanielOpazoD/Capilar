# Desde Research/Tejido44
tejido44="$PWD"
cd ../Evidencia43 || return 1
. ./entorno.sh
cd "$tejido44" || return 1
export PYTHONPATH="$tejido44:$PYTHONPATH"
work="$base/r44"
