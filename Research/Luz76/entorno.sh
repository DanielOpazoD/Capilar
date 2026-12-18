luz76="$PWD"
cd ../Especialistas75 || return 1
. ./entorno.sh || return 1
cd "$luz76" || return 1
export PYTHONPATH="$luz76:$PYTHONPATH"
