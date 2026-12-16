#!/bin/bash
set -eu
cd "$(dirname "$0")"
. ./entorno.sh
test ! -e salvaguarda41.sha256
cp "$work"/salvaguarda.json datos/
(cd "$work"; shasum -a 256 salvaguarda.json) > salvaguarda41.sha256
shasum -a 256 Salvaguarda.md salvaguarda41.py analizarS41.py evaluarS41.py Capilar41S.command > codigoS41.sha256
