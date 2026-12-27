# Cargar desde Research/Lentos37
lento="$PWD"
cd ../Final36 || return 1
. ./entorno.sh
cd "$lento" || return 1
export PYTHONPATH="$lento:$PYTHONPATH" VECLIB_MAXIMUM_THREADS=1
work="$base/r37"
