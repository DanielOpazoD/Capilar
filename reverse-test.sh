#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
d=build/Reverse.app/Contents
mkdir -p "$d"/{MacOS,Resources}
cp Resources/*.{json,mlmodel} "$d/Resources/"
for k in 90 180 270;do ffmpeg -loglevel error -display_rotation "$k" -i Resources/Una.mp4 -c copy -y "build/una-$k.mov"; done
swiftc -j 4 -suppress-warnings -O Sources/{Reader,Signal,Stability,Spatial,FollowUp,Context,CurveCheck,ColorEnvelope,PointSupport,ColorRisk,Measure,Contact,Reflow,Tracker,Control,Review,Anatomy,Decision,PadNet,Pulp}.swift Tests/Reverse.swift -o "$d/MacOS/Reverse"
"$d/MacOS/Reverse"
