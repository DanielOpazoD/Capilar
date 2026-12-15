#!/bin/bash
set -euo pipefail
umask 077
cd "$(dirname "$0")/../.."
src=Research/Observador
lab=build/observador
swiftc -g "$src/"{Programa,Informe,Sesion,Interfaz}.swift "$src/Tests/Probar.swift" -o "$lab/probar"
"$lab/probar" "$lab/piloto/pack" "$lab/capturas"
