final58="$PWD"
cd ../Contrafactual57 || return 1
. ./entorno.sh
cd "$final58" || return 1
export PYTHONPATH="$final58:$PYTHONPATH" PYTHONDONTWRITEBYTECODE=1
work="$base/r58"
