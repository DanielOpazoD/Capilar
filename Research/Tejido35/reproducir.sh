#!/bin/bash
# Desde una copia con los bancos de 30 a 34 y build/r35 vacío.
set -eu
cd "$(dirname "$0")"
. ./entorno.sh
export NCPU="${NCPU:-5}"
if test -e "$work/politica.json"; then
    echo "Ya existe una política local en $work. Para comprobarla usa verificar.sh." >&2
    exit 1
fi
prepare_bank() {
    "$p" simular35.py "$@"
    "$p" preparar35.py "$@"
    "$p" campos35.py "$@"
    "$p" optica35.py "$@"
}
prepare_bank forma
"$p" campos35.py aula gemelos aprende contraste curso forma30
"$p" optica35.py aula gemelos aprende contraste curso forma30
"$p" contraste35.py forma
"$p" formar35.py tejido color ritmo
prepare_bank elige focos ajusta
"$p" referencia35.py elige focos ajusta
"$p" predecir35.py elige focos ajusta
"$p" intervenir35.py intervenir elige
"$p" ajustar35.py
"$p" sombra35.py --formar
(cd "$work"; shasum -a 256 pesos/*.pt politica.json > congelado35.sha256)
prepare_bank examen reto
"$p" referencia35.py examen reto
"$p" predecir35.py examen reto
"$p" intervenir35.py verificar examen
"$p" evaluar35.py
"$p" contraste35.py examen
"$p" intervenir35.py intervenir examen
"$p" repetir35.py --preparar
"$p" repetir35.py
"$p" ideal35.py
"$p" cortar35.py
"$p" veto35.py
prepare_bank destellos
"$p" referencia35.py destellos
"$p" predecir35.py destellos
"$p" destellos35.py
"$p" sombra35.py
"$p" coste35.py
"$p" recorte35.py
"$p" ventana35.py
"$p" atribuir35.py
"$p" simular35.py luzForma
"$p" preparar35.py luzForma
"$p" campos35.py luzForma
"$p" formar_tinte35.py
(cd "$work"; shasum -a 256 tinte.npz tinte.json > tinte35.sha256)
prepare_bank luzPrueba
"$p" referencia35.py luzPrueba
"$p" predecir35.py luzPrueba
"$p" evaluar_tinte35.py
"$p" archivos35.py
"$p" pruebas35.py
