#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p build/Palmar.app/Contents/{MacOS,Resources}
for degrees in 90 180 270; do
  ffmpeg -nostdin -v error -display_rotation "$degrees" -i Resources/Pulpejo.mp4 -c copy -y "build/Pulpejo-$degrees.mp4"
done
ffmpeg -nostdin -v error -i Resources/Pulpejo.mp4 -vf tpad=start_duration=0.2:color=black -an -y build/Pulpejo-negro.mp4
ffmpeg -nostdin -v error -f lavfi -i color=gray:s=320x320:r=30:d=15 -an -y build/Pulpejo-largo.mp4
sed '/^@main struct CapilarApp/,$d' Sources/App.swift >build/Views21.swift
swiftc -j 5 -O -suppress-warnings -parse-as-library Sources/{Reader,Signal,Stability,Spatial,FollowUp,Context,CurveCheck,ColorEnvelope,PointSupport,ColorRisk,Measure,Contact,Reflow,Tracker,Control,Review,Anatomy,Decision,PadNet,Pulp,PadMap}.swift build/Views21.swift Tests/PalmarTest.swift -o build/Palmar.app/Contents/MacOS/Palmar
cp Resources/*.{json,mlmodel} build/Palmar.app/Contents/Resources/
build/Palmar.app/Contents/MacOS/Palmar
