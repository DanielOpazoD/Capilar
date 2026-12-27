# Desde la carpeta de esta ronda
base228="$PWD"
cd ../Ciclos222 || return 1
. ./entorno.sh || return 1
cd "$base228" || return 1
export PYTHONPATH="$base228:$PYTHONPATH"
