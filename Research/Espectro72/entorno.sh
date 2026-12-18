espectro72="$PWD"
cd ../Contrastes71 || return 1
. ./entorno.sh || return 1
cd "$espectro72" || return 1
export PYTHONPATH="$espectro72:$PYTHONPATH"
