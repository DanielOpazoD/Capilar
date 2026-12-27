espera52="$PWD"
cd ../Centro51 || return 1
. ./entorno.sh
cd "$espera52" || return 1
export PYTHONPATH="$espera52:$PYTHONPATH" PYTHONDONTWRITEBYTECODE=1
work="$base/r52"
