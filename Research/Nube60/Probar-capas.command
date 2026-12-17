#!/bin/zsh
set -e
cd "${0:A:h}"
export PATH="$PATH:/opt/homebrew/bin:/usr/local/bin"
echo 'Capilar 60 · Comparación local de diez condiciones. No se conecta a Google Cloud.'
for p in "${PYTHON:-}" "$PWD/../../../work/env/bin/python" "$PWD/.venv/bin/python" "$PWD/../../../.venv/bin/python" python3; do
  if [[ -n "$p" ]] && "$p" -c 'import numpy,sys;sys.exit(sys.version_info<(3,10))' 2>/dev/null; then
    exec "$p" -B comparar.py
  fi
done
echo 'Se necesita Python con NumPy. Las versiones probadas fueron 3.12 y 2.5.5, respectivamente.'
exit 2
