#!/bin/bash
# Ejecutar desde Research/Ciclos602 con entorno.sh cargado.
set -euo pipefail
"$P" -Bu extraer602.py signals "$@"
"$P" -Bu trayectoria603.py "$@"
"$P" -Bu extraer602.py frozen "$@"
"$P" -Bu red604.py cache "$@"
"$P" -Bu experto604.py "$@"
"$P" -Bu referencia606.py "$@"
