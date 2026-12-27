optica49="$PWD"
cd ../Huella48 || return 1
. ./entorno.sh
cd "$optica49" || return 1
export PYTHONPATH="$optica49:$PYTHONPATH" PYTHONDONTWRITEBYTECODE=1
work="$base/r49"
