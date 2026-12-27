#!/bin/bash
# Evaluación sintética en local. Nunca provisiona servicios ni instala software.
set -eo pipefail
cd "$(dirname "$0")"
source entorno.sh
set -u
pruebas_674() {
  "$P" -B -m unittest discover -p 'pruebas*.py'
}
case "${1:-}" in
  --pruebas) pruebas_674; exit ;;
  --examen)
    "$P" -Bu reserva674.py
    "$P" -Bu reserva674.py --controles
    "$P" -Bu examen674.py
    exit ;;
  --todo) ;;
  *) echo 'Uso bash reproducir674.sh --pruebas|--examen|--todo' >&2; exit 2 ;;
esac
# --todo requiere los resultados de 664/665 en build/ciclos660.
for file in Predicciones664.csv Predicciones665.csv PrediccionesSwift664.csv swift664.json swift664/raw00000.npz; do
  test -f "../../build/ciclos660/$file" || { echo "Falta $file" >&2; exit 1; }
done
"$P" -Bu luz670.py --workers 4
for split in cal test replica; do
  "$P" -Bu banco671.py "$split"
  if [[ "$split" != replica ]]; then "$P" -Bu evaluar671.py "$split"; fi
  "$P" -Bu reloj673.py "$split"
done
"$P" -Bu transferencia673.py
"$P" -Bu entrenar674.py
# Examinar siempre la copia congelada en el repositorio.
bash reproducir674.sh --examen
"$P" -Bu replica674.py
"$P" -Bu auditar674.py
"$P" -Bu deriva675.py
"$P" -Bu escala675.py
"$P" -Bu verificar674.py
pruebas_674
