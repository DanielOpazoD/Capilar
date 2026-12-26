#!/bin/bash
# Usa pesos locales. La simulación del flujo de iPhone necesita macOS y Xcode.
set -eo pipefail
cd "$(dirname "$0")"
source entorno.sh
set -u
export CAPILAR_PYTHON="$P"
if [[ "${1:-}" = "--pruebas" ]]; then
    # Algunas regresiones históricas necesitan bancos de 596 ajenos al paquete.
    extra=()
    if [[ -f ../../build/ciclos596/verifica.npz && -f ../../build/ciclos596/swift.json && -f ../../build/ciclos596/historico.json ]]; then
        extra=(pruebas597 pruebas599 pruebas600h pruebas600)
    else
        echo "Sin los bancos históricos locales de 596. Se omiten sus cuatro módulos de regresión dependientes." >&2
    fi
    "$P" -B -m unittest pruebas618 pruebas615 pruebas_geometria614 \
        pruebas_adversario618 pruebas_banco618 pruebas612r pruebas612 \
        pruebas_reconstruir610 pruebas_red609 pruebas_evaluar612 \
        pruebas_objetivo608 pruebas_selector607 pruebas607 pruebas_huella602 \
        pruebas_transferencia602 pruebas601 pruebas596p pruebas596d ${extra[@]+"${extra[@]}"}
    exit
fi
if [[ -n "${1:-}" ]]; then
    echo "Uso: bash reproducir618.sh [--pruebas]" >&2
    exit 2
fi
"$P" -Bu banco618.py
"$P" -Bu adversario618.py
"$P" -Bu inferir616.py central618 luz618 par618 swift618 tono618
"$P" -Bu evaluar618.py
"$P" -Bu ejemplos618.py
"$P" -B visor618.py --salida "$B/Capilar618.html"
"$P" -Bu banco619.py
"$P" -Bu swift619.py
"$P" -Bu evaluar619.py
"$P" -Bu banco619.py --ciclo 620
"$P" -Bu swift619.py --ciclo 620
"$P" -Bu evaluar619.py --ciclo 620
"$P" -Bu seleccion620.py "$B/Resultados620.json"
"$P" -B visor620.py --salida "$B/Capilar620.html"
"$P" -Bu banco621.py
"$P" -Bu swift621.py
"$P" -Bu evaluar619.py --ciclo 621
"$P" -Bu comparar621.py
"$P" -B visor621.py --salida "$B/Capilar621.html"
bash reproducir618.sh --pruebas
