confianza53="$PWD"
cd ../Espera52 || return 1
. ./entorno.sh
cd "$confianza53" || return 1
export PYTHONPATH="$confianza53:$PYTHONPATH" PYTHONDONTWRITEBYTECODE=1
work="$base/r53"
