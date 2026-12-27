#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
z="$1"; w="$2"; b="$3"; split="$4"
p="${PYTHON:-python3}"
"$p" extraer27.py "$z" "$z" "$split"
"$p" auditor27.py "$z" "$z" "$split"
"$p" base27.py "$z" "$w" "$b" "$split"
