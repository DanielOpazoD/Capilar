# Cargar desde Research/Piloto33, donde está este archivo.
piloto="$PWD"
cd ../Anatomia32 || return 1
. ./entorno.sh
cd "$piloto" || return 1
export PYTHONPATH="$piloto:$PYTHONPATH" PYTHONDONTWRITEBYTECODE=1
work="$base/r33"
