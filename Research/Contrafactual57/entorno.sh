contrafactual57="$PWD"
cd ../Persistencia56 || return 1
. ./entorno.sh
cd "$contrafactual57" || return 1
export PYTHONPATH="$contrafactual57:$PYTHONPATH" PYTHONDONTWRITEBYTECODE=1
work="$base/r57"
