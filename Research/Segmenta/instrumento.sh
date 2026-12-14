#!/bin/bash
set -eu
cd "$(dirname "$0")/../.."
mkdir -p build
file=build/QCRT.mp4
curl -fsSL --max-time 90 'https://pmc-oa-opendata.s3.amazonaws.com/PMC6501379.1/40560_2019_382_MOESM1_ESM.mp4' >"$file"
echo "c624cf5b1d2dd1e357f3f52e99f7cf5c70d9bc1a9c01a09855cdd1d58b3e87b9  $file" | shasum -a 256 -c -
./bench21.sh
./mapa.sh
build/Pulp.app/Contents/MacOS/Pulp "$file" >build/rechazo.json
build/Mapa.app/Contents/MacOS/Mapa "$file" >build/mapa.json
python3 - <<'PY'
import json
assert 'seconds' not in json.load(open('build/rechazo.json'))
assert not json.load(open('build/mapa.json'))['regions']
print('Control de vista dorsal sin tiempo ni propuestas.')
PY
