especialistas75="$PWD"
cd ../Revision74 || return 1
. ./entorno.sh || return 1
cd "$especialistas75" || return 1
export PYTHONPATH="$especialistas75:$PYTHONPATH"
