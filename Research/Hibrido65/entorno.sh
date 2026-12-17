hibrido65="$PWD"
cd ../Fidelidad64 || return 1
. ./entorno.sh || return 1
cd "$hibrido65" || return 1
export PYTHONPATH="$hibrido65:$PYTHONPATH" PYTHONDONTWRITEBYTECODE=1
work="$base/r65"
