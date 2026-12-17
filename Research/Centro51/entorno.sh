centro51="$PWD"
cd ../Densidad50 || return 1
. ./entorno.sh
cd "$centro51" || return 1
export PYTHONPATH="$centro51:$PYTHONPATH" PYTHONDONTWRITEBYTECODE=1
work="$base/r51"
