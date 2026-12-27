# Cargar desde Research/Evidencia43.
evidencia43="$PWD"
cd ../Pausas42 || return 1
. ./entorno.sh
cd "$evidencia43" || return 1
export PYTHONPATH="$evidencia43:$PYTHONPATH" PYTHONDONTWRITEBYTECODE=1
work="$base/r43"
