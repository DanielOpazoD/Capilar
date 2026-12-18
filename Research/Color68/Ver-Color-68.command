#!/bin/bash
set -eo pipefail
umask 077
cd "$(dirname "$0")"
if [[ ! -f local68.py ]]; then cd ../../Capilar/Research/Color68; fi
export PATH="/opt/homebrew/bin:/usr/local/bin:$PATH"
P="${P:-$PWD/../../../work/env/bin/python}"
. ./entorno.sh
if [[ $# -eq 0 ]]; then set -- --elegir; fi
exec "$P" -B local68.py "$@"
