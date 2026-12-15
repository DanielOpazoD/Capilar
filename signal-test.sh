#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p build
swiftc -O Sources/Signal.swift Tests/SignalTest.swift -o build/SignalTest
build/SignalTest
swiftc -O Sources/Signal.swift Sources/Stability.swift Tests/StabilityTest.swift -o build/StabilityTest
build/StabilityTest
swiftc -O Sources/{Signal,Stability,Spatial,FollowUp,Context}.swift Tests/ContextTest.swift -o build/ContextTest
build/ContextTest
swiftc -O Sources/{Signal,Spatial}.swift Tests/SpatialTest.swift -o build/SpatialTest
build/SpatialTest
swiftc -O Sources/{Signal,Stability,FollowUp}.swift Tests/FollowUpTest.swift -o build/FollowUpTest
build/FollowUpTest
swiftc -O Sources/{Signal,Stability,Spatial,FollowUp,Context}.swift Tests/OpticalTimingTest.swift -o build/OpticalTimingTest
build/OpticalTimingTest
swiftc -O Sources/{Signal,Stability,Spatial,FollowUp,Context}.swift Tests/EndpointTest.swift -o build/EndpointTest
build/EndpointTest
swiftc -O Sources/{Signal,Stability,Spatial,FollowUp,Context}.swift Tests/RefreshTest.swift -o build/RefreshTest
build/RefreshTest
swiftc -O Sources/{Signal,Stability,Spatial,FollowUp,Context,CurveCheck}.swift Tests/CurveCheckTest.swift -o build/CurveCheckTest
build/CurveCheckTest
swiftc -O Sources/ColorEnvelope.swift Tests/ColorEnvelopeTest.swift -o build/ColorEnvelopeTest
build/ColorEnvelopeTest
swiftc -O Sources/{ColorEnvelope,PointSupport}.swift Tests/PointSupportTest.swift -o build/PointSupportTest
build/PointSupportTest
