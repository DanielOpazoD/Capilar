# Cargar desde Research/Ciclos234.
base234="$PWD"
cd ../Ciclos228 || return 1
. ./entorno.sh || return 1
cd "$base234" || return 1
export PYTHONPATH="$base234:$PYTHONPATH"
