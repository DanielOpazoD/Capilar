#!/bin/bash
set -eu
cd "$(dirname "$0")/../.."
python3 Research/Segmenta/piloto.py
p=build/Ensayo.app/Contents
mkdir -p "$p"/{MacOS,Resources}
swiftc -j 5 -suppress-warnings -O Sources/{Reader,Signal,Stability,Spatial,FollowUp,Context,CurveCheck,ColorEnvelope,PointSupport,ColorRisk,Measure,Contact,Reflow,Tracker,Control,Review,Anatomy,Decision,Pulp,PadNet}.swift Research/Segmenta/Probe.swift -o "$p/MacOS/Ensayo"
cp Resources/*.{json,mlmodel} "$p/Resources"
out=Research/Segmenta/final/reserva215
BENCH="$p/MacOS/Ensayo" THREADS=4 DEST="$out" python3 Research/Pulp/runner.py piloto
python3 Research/Segmenta/piloto.py "$out"
