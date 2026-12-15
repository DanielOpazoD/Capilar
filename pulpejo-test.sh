#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p build/Palmar.app/Contents/{MacOS,Resources}
for degrees in 90 180 270; do
  ffmpeg -nostdin -v error -display_rotation "$degrees" -i Resources/Pulpejo.mp4 -c copy -y "build/Pulpejo-$degrees.mp4"
done
sed '/^@main struct CapilarApp/,$d' Sources/App.swift >build/Views21.swift
swiftc -j 5 -O -suppress-warnings -parse-as-library Sources/{Reader,Signal,Measure,Contact,Reflow,Tracker,Control,Review,Anatomy,Decision,PadNet,Pulp,PadMap}.swift build/Views21.swift Tests/PalmarTest.swift -o build/Palmar.app/Contents/MacOS/Palmar
cp Resources/*.{json,mlmodel} build/Palmar.app/Contents/Resources/
build/Palmar.app/Contents/MacOS/Palmar
