#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p build
swiftc -O Sources/Signal.swift Tests/SignalTest.swift -o build/SignalTest
build/SignalTest
swiftc -O Sources/Signal.swift Sources/Stability.swift Tests/StabilityTest.swift -o build/StabilityTest
build/StabilityTest
swiftc -O Sources/{Signal,Stability,Context}.swift Tests/ContextTest.swift -o build/ContextTest
build/ContextTest
