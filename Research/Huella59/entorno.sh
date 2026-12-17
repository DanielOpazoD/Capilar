huella59="$PWD"
cd ../Final58 || return 1
. ./entorno.sh
cd "$huella59" || return 1
export PYTHONPATH="$huella59:$PYTHONPATH" PYTHONDONTWRITEBYTECODE=1
work="$base/r59"
