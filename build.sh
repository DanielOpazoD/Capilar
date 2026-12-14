#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
app="${1:-build/Capilar.app}"
mkdir -p "$app/Contents/MacOS" "$app/Contents/Resources" build
swiftc -j 5 -O -target arm64-apple-macos14 -parse-as-library Sources/*.swift -o build/Capilar
cp build/Capilar "$app/Contents/MacOS/"
cp Resources/* "$app/Contents/Resources/"
cp Info.plist "$app/Contents/"
codesign --force --sign - "$app"
codesign --verify --strict "$app"
