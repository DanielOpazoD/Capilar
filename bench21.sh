#!/bin/bash
set -eu
cd "$(dirname "$0")"
out=build/Pulp.app/Contents
mkdir -p "$out"/{MacOS,Resources}
swiftc -j 6 -O -suppress-warnings Sources/{Reader,Signal,Stability,Spatial,FollowUp,Context,CurveCheck,ColorEnvelope,PointSupport,ColorRisk,Measure,Contact,Reflow,Tracker,Control,Review,Anatomy,Decision,PadNet,Pulp}.swift Research/Pulp/Bench.swift Research/Factores15/Pausas.swift -o "$out/MacOS/Pulp"
cp Resources/*.{json,mlmodel} "$out/Resources/"
