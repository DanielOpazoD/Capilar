#!/bin/bash
# Laboratorio reproducible con los pesos registrados. No crea recursos remotos.
set -eo pipefail
cd "$(dirname "$0")"
source entorno.sh
set -u
export CAPILAR_PYTHON="$P"
pruebas_659() {
    "$P" -B -m unittest discover -p 'pruebas*.py'
    bash ../Ciclos644/reproducir652.sh --pruebas
}
preparar_659() {
    local b
    local -a series=()
    for b in "$@"; do
        series+=("$b"base "$b"tono "$b"deriva)
    done
    "$P" -Bu banco653.py "$@" --workers "${CAPILAR_PROCESOS:-6}"
    "$P" -Bu extraer655.py "${series[@]}"
    "$P" -Bu perfil656.py "${series[@]}"
    "$P" -Bu inferir654.py "${series[@]}"
}
case "${1:-}" in
    --pruebas)
        pruebas_659
        exit ;;
    --desarrollo)
        # Requiere las características de desarrollo archivadas en ciclos644.
        preparar_659 e651 f651 g652 h652
        "$P" -Bu entrenar656.py
        "$P" -Bu desarrollo657.py
        exit ;;
    '') ;;
    *) echo 'Uso bash reproducir659.sh [--pruebas|--desarrollo]' >&2; exit 2 ;;
esac
preparar_659 e658 f658
"$P" -Bu swift658.py
"$P" -Bu ensayo658.py
"$P" -Bu comprobar659.py 658
preparar_659 g659 h659
"$P" -Bu confirmar659.py
"$P" -Bu comprobar659.py 659
"$P" -Bu balance659.py
"$P" -Bu precision659.py
"$P" -Bu visor658.py
"$P" -Bu optica659.py preparar 658 659 --workers 3
for fase in 658 659; do
    "$P" -Bu optica659.py evaluar "$fase" --device "${CAPILAR_654:-cpu}"
done
"$P" -Bu sintesis659.py
"$P" -Bu historia659.py
"$P" -Bu luz659.py
pruebas_659
