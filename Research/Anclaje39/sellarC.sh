#!/bin/bash
set -eu
cd "$(dirname "$0")"
. ./entorno.sh
shasum -a 256 PlanC.md bancoC39.py politicaC39.py desarrolloC39.py analizarC39.py evaluarC39.py > "$work/codigoC39.sha256"
