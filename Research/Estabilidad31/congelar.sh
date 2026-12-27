#!/bin/bash
set -euo pipefail
cd "$1"
shasum -a 256 testigo.pt pareado.pt escala.pt seleccion31.json modelo31.json > congelado31.sha256
