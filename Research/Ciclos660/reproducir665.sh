#!/bin/bash
# Ensayos locales con pesos congelados. No crea recursos en la nube.
set -eo pipefail
cd "$(dirname "$0")"
source entorno.sh
set -u
export CAPILAR_PYTHON="$P"
pruebas_665() {
    "$P" -B -m unittest discover -p 'pruebas*.py'
    bash ../Ciclos653/reproducir659.sh --pruebas
}
preparar_665() {
    local b
    local -a series=()
    for b in "$@"; do
        series+=("$b"base "$b"tono "$b"deriva)
    done
    "$P" -Bu banco660.py "$@" --workers "${CAPILAR_PROCESOS:-6}"
    "$P" -Bu entrenar660.py --extraer "$@"
    "$P" -Bu inferir661.py "${series[@]}"
}
case "${1:-}" in
    --pruebas)
        pruebas_665
        exit ;;
    --desarrollo)
        # Se requieren las matrices de desarrollo archivadas en ciclos653.
        preparar_665 e658 f658 g659 h659
        "$P" -Bu entrenar660.py
        "$P" -Bu entrenar662.py
        "$P" -Bu desarrollo663.py
        exit ;;
    '') ;;
    *) echo 'Uso bash reproducir665.sh [--pruebas|--desarrollo]' >&2; exit 2 ;;
esac
preparar_665 e664 f664
"$P" -Bu swift664.py
"$P" -Bu ensayo664.py
"$P" -Bu comprobar665.py 664
preparar_665 g665 h665
"$P" -Bu confirmar665.py
"$P" -Bu comprobar665.py 665
"$P" -Bu balance665.py
"$P" -Bu lecturas665.py
"$P" -Bu perdidas665.py
"$P" -Bu contraste664.py
"$P" -Bu precision665.py
"$P" -Bu visor664.py
"$P" -Bu auditar_color660.py --preparar 664 665
"$P" -Bu auditar_color660.py 664 665
"$P" -Bu sintesis665.py
"$P" -Bu luz665.py
pruebas_665
