#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p build
swiftc -O Sources/Signal.swift Tests/SignalTest.swift -o build/SignalTest
build/SignalTest
