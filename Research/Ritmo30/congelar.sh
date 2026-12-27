#!/bin/bash
set -euo pipefail
cd "$1"
shasum -a 256 directa.pt tardia.pt local.pt ritmo.pt perfil30.joblib seleccion30.json modelo30.json >congelado30.sha256
