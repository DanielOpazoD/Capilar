densidad50="$PWD"
cd ../Optica49 || return 1
. ./entorno.sh
cd "$densidad50" || return 1
export PYTHONPATH="$densidad50:$PYTHONPATH" PYTHONDONTWRITEBYTECODE=1
work="$base/r50"
