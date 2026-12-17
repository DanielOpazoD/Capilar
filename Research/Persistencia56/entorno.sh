persistencia56="$PWD"
cd ../Propagacion55 || return 1
. ./entorno.sh
cd "$persistencia56" || return 1
export PYTHONPATH="$persistencia56:$PYTHONPATH" PYTHONDONTWRITEBYTECODE=1
work="$base/r56"
