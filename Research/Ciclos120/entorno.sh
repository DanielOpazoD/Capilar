base120="$PWD"
cd ../Ciclos114 || return 1
. ./entorno.sh || return 1
cd "$base120" || return 1
export PYTHONPATH="$base120:$PYTHONPATH"
