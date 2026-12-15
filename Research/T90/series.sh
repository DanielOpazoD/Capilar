#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/../.."
d=build/T90/Series.app/Contents
mkdir -p "$d"/{MacOS,Resources}
cp Resources/*.{json,mlmodel} "$d/Resources/"
swiftc -O -j 5 -suppress-warnings Sources/{Reader,Signal,Stability,Spatial,FollowUp,Context,CurveCheck,ColorEnvelope,PointSupport,ColorRisk,Measure,Contact,Reflow,Tracker,Control,Review,Anatomy,Decision,PadNet,Pulp}.swift Research/T90/Series.swift -o "$d/MacOS/Series"
