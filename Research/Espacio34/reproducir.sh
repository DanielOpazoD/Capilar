#!/bin/bash
# Usar un directorio de resultados nuevo para reconstruir desde formación.
set -eu
cd "$(dirname "$0")"
. ./entorno.sh
export NCPU="${NCPU:-5}"
if test -e "$work/politica.json"; then
  echo "Ya existe una política en $work. Para comprobarla usa verificar.sh." >&2
  exit 1
fi
dev=(elige desarrollo ajuste seleccion elige30 calibracion)
exams=(prueba desafio examen reto lento confirma mezcla31 final31 camara31 habitual31 negativos31)
"$p" simular34.py aula seleccion calibracion
"$p" preparar34.py aula seleccion calibracion
"$p" rejilla34.py forma30 curso aprende contraste aula "${dev[@]}"
"$p" referencia34.py "${dev[@]}"
"$p" formar34.py
"$p" predecir34.py todos "${dev[@]}"
"$p" contorno34.py elige seleccion calibracion
"$p" recuperar34.py elige seleccion calibracion
"$p" liberar34.py elige seleccion calibracion desarrollo ajuste
"$p" elegir34.py
"$p" calibrar34.py
(cd "$work"; shasum -a 256 pesos/*.pt politica.json > congelado.sha256)
"$p" simular34.py prueba desafio
"$p" preparar34.py prueba desafio
"$p" transferir34.py
"$p" rejilla34.py "${exams[@]}"
"$p" referencia34.py "${exams[@]}" transferencia
"$p" predecir34.py todos "${exams[@]}" transferencia
"$p" contorno34.py prueba desafio
"$p" recuperar34.py prueba desafio
"$p" liberar34.py prueba desafio examen reto lento confirma
"$p" evaluar34.py
"$p" auditar34.py
"$p" sitios34.py
"$p" atencion34.py
"$p" finales34.py lento prueba
"$p" simular34.py gemelos
"$p" preparar34.py gemelos
"$p" rejilla34.py gemelos
"$p" gemelos34.py
(cd "$work"; shasum -a 256 pesos/estable-*.pt > replica.sha256)
"$p" simular34.py replica adversos
"$p" preparar34.py replica adversos
"$p" rejilla34.py replica adversos
"$p" referencia34.py replica adversos
"$p" predecir34.py todos replica adversos
"$p" liberar34.py replica adversos
"$p" replica34.py
"$p" posterior34.py
"$p" coste34.py
"$p" pruebas34.py
