#!/bin/bash
set -euo pipefail
cd "$1"
shasum -a 256 plain-28*.pt x-28*.pt luz-*.pt reloj.joblib veto.joblib selector.joblib modelo.json > congelado.sha256
