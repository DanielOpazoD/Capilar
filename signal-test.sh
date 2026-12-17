#!/bin/bash
# Compilar una vez junto a las dependencias reales del lector espacial.
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p build
stage="$(mktemp -d "$PWD/build/signal.XXXXXXXX")"
trap 'rm -rf "$stage"' EXIT
tests=(Signal Stability Context Spatial FollowUp OpticalTiming Endpoint Refresh CurveCheck ColorEnvelope PointSupport)
sources=()
for source in Sources/*.swift; do
  if [[ "$source" != "Sources/App.swift" ]]; then
    sources+=("$source")
  fi
done
# Cada prueba sigue siendo ejecutable por sí sola. Solo las copias temporales
# comparten una entrada para evitar recompilar el lector once veces.
{
  echo '@main struct SignalSuite { static func main() throws {'
  for test in "${tests[@]}"; do
    sed 's/^@main[[:space:]]*//' "Tests/${test}Test.swift" > "$stage/${test}Test.swift"
    case "$test" in
      Signal|Refresh|PointSupport) echo "try ${test}Test.main()" ;;
      *) echo "${test}Test.main()" ;;
    esac
  done
  echo '} }'
} > "$stage/SignalSuite.swift"
swiftc -j 5 -O -parse-as-library "${sources[@]}" "$stage"/*.swift -o "$stage/SignalSuite"
"$stage/SignalSuite"
