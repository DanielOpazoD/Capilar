trayectorias60="$PWD"
cd ../Huella59 || return 1
. ./entorno.sh
cd "$trayectorias60" || return 1
export PYTHONPATH="$trayectorias60:$PYTHONPATH" PYTHONDONTWRITEBYTECODE=1
work="$base/r60"
