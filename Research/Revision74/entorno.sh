revision74="$PWD"
cd ../Trayectorias73 || return 1
. ./entorno.sh || return 1
cd "$revision74" || return 1
export PYTHONPATH="$revision74:$PYTHONPATH"
