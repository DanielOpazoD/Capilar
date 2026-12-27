umbral45="$PWD"
cd ../Tejido44 || return 1
. ./entorno.sh
cd "$umbral45" || return 1
export PYTHONPATH="$umbral45:$PYTHONPATH"
work="$base/r45"
