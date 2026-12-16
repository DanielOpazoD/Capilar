#!/bin/bash
set -euo pipefail
cd "$1"
shasum -a 256 base-x-2701.pt pares-x-2701.pt pares-prior-2701.pt pares-plain-2702.pt \
    masa-x-2701.pt masa-prior-2701.pt doble-x-29391.pt cola.joblib selector29.json modelo29.json > congelado29.sha256
