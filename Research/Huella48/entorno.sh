huella48="$PWD"
cd ../Innovacion47 || return 1
. ./entorno.sh
cd "$huella48" || return 1
export PYTHONPATH="$huella48:$PYTHONPATH" PYTHONDONTWRITEBYTECODE=1
work="$base/r48"
