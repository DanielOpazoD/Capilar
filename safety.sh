#!/bin/bash
set -eu
cd "$(dirname "$0")"
mkdir -p build
swiftc -O -suppress-warnings Sources/{Reader,Signal,Stability,Spatial,FollowUp,Context,CurveCheck,ColorEnvelope,PointSupport,ColorRisk,Measure,Contact,Reflow,Tracker,Control,Review,Anatomy,Decision,PadNet,Pulp}.swift Tests/Safety.swift -o build/safety
build/safety
