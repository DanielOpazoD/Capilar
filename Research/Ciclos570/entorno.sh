c570="$PWD"
if [ -f ../Ciclos558/entorno.sh ] && [ -z "${CAPILAR_PYTHON:-}" ]; then
  cd ../Ciclos564 || return 1
  . ./entorno.sh || return 1
  cd "$c570" || return 1
else
  export P="${CAPILAR_PYTHON:-python3}"
  export B="$PWD/../../build/ciclos564"
fi
export PYTHONPATH="$c570:$c570/../Ciclos564:${PYTHONPATH:-}"
export B568="$B" B="$PWD/../../build/ciclos570" N="$PWD/../../build/ciclos570/nube"
export I="$B/ios"
