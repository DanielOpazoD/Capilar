# Desde Research/Color41
color41="$PWD"
export PYTHON="${PYTHON:-$PWD/../../../work/env/bin/python}"
cd ../Estados40 || return 1
. ./entorno.sh
cd "$color41" || return 1
export PYTHONPATH="$color41:$PYTHONPATH" PYTHONDONTWRITEBYTECODE=1
work="$base/r41"
