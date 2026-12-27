fidelidad64="$PWD"
cd ../Rastreo63 || return 1
. ./entorno.sh || return 1
cd "$fidelidad64" || return 1
export PYTHONPATH="$fidelidad64:$PYTHONPATH" PYTHONDONTWRITEBYTECODE=1
work="$base/r64"
