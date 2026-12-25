#!/bin/bash
set -eo pipefail
cd "$(dirname "$0")"
. ./entorno.sh
for g in "$@";do
 if [[ $g != ajuste ]];then
   "$P" -Bu matrices550.py "$g"
 fi
 "$P" -Bu inferir550.py "$g"
done
