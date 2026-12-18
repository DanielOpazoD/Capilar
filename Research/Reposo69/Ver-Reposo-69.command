#!/bin/bash
set -eo pipefail
umask 077
cd "$(dirname "$0")"
if [[ ! -f local69.py ]]; then cd ../../Capilar/Research/Reposo69; fi
export PATH="/opt/homebrew/bin:/usr/local/bin:$PATH"
P="${P:-$PWD/../../../work/env/bin/python}"
. ./entorno.sh
if [[ $# -eq 0 ]];then set -- --elegir;fi
exec "$P" -B local69.py "$@"
