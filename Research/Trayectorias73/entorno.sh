trayectorias73="$PWD"
cd ../Espectro72 || return 1
. ./entorno.sh || return 1
cd "$trayectorias73" || return 1
export PYTHONPATH="$trayectorias73:$PYTHONPATH"
