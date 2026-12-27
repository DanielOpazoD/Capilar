eleccion54="$PWD"
cd ../Confianza53 || return 1
. ./entorno.sh
cd "$eleccion54" || return 1
export PYTHONPATH="$eleccion54:$PYTHONPATH" PYTHONDONTWRITEBYTECODE=1
work="$base/r54"
