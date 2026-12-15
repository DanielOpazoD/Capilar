#!/bin/bash
set -eu
cd "$(dirname "$0")"
out=build/Mapa.app/Contents
mkdir -p "$out"/{Resources,MacOS}
cp Resources/{Pad,Nail}.mlmodel "$out/Resources/"
swiftc -j 6 -O -suppress-warnings Sources/{Reader,Signal,Stability,Spatial,FollowUp,Context,CurveCheck,ColorEnvelope,PointSupport,ColorRisk,Measure,Contact,Reflow,Tracker,Control,Review,Anatomy,Decision,PadNet,Pulp,PadMap}.swift Research/Optica/Map.swift -o "$out/MacOS/Mapa"
