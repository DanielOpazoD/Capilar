#!/bin/bash
# Argumentos: Python con cv2 y numpy, archivo ZIP de fotografías, Python con torch y coremltools
set -euo pipefail
cd "$(dirname "$0")/../.."
umask 077
mkdir -p build
swiftc -O -parse-as-library Research/Segmenta/Pose.swift -o build/Pose
"$1" Research/Segmenta/extraer.py "$2"
cmp build/real.json Research/Segmenta/final/real.json
build/Pose >build/pose.txt
"$1" Research/Segmenta/parches.py
"$3" Research/Segmenta/entrenar.py
