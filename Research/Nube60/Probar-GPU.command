#!/bin/zsh
set -eu
cd "${0:A:h}"
export PATH="$PATH:/opt/homebrew/bin:/usr/local/bin"
echo 'Capilar 60 · Verificación local de ambos pilotos sin conexión a Google'
for p in "${PYTHON:-}" "$PWD/.venv/bin/python" "$PWD/../../../work/env/bin/python" python3; do
  [[ -n "$p" ]] || continue
  if ! "$p" -B -c 'import sys,numpy,torch;sys.exit(sys.version_info<(3,11))' 2>/dev/null; then
    if [[ "$p" == "$PWD/../../../work/env/bin/python" && -d "$PWD/../../../Capilar/build/r26/py/torch" ]]; then
      export PYTHONPATH="$PWD/../../../Capilar/build/r26/py"
      "$p" -B -c 'import numpy,torch' 2>/dev/null || continue
    else
      continue
    fi
  fi
  "$p" -B -m unittest verificar_gpu comprobar_replica
  "$p" -B contraste_gpu.py
  "$p" -B evaluar_replica.py
  echo 'Comprobación completa. Abre Comparacion.html para ver los resultados.'
  exit 0
done
echo 'Esta prueba necesita Python, NumPy y PyTorch. Las versiones probadas están en README.md.'
exit 2
