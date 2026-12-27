#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p build/Panel.app/Contents/{MacOS,Resources}
sed '/^@main struct CapilarApp/,$d' Sources/App.swift >build/Views.swift
swiftc -j 5 -O -suppress-warnings -parse-as-library Sources/{Reader,Signal,Stability,Spatial,FollowUp,Context,CurveCheck,ColorEnvelope,PointSupport,ColorRisk,Measure,Contact,Reflow,Tracker,Control,Review,Anatomy,Decision,PadNet,Pulp,PadMap}.swift build/Views.swift Tests/Panel.swift -o build/Panel.app/Contents/MacOS/Panel
cp Resources/*.{json,mlmodel} build/Panel.app/Contents/Resources/
build/Panel.app/Contents/MacOS/Panel
