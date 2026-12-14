#!/bin/bash
set -euo pipefail
if [[ $# != 2 ]];then echo 'Indica el primer suplemento de I-MICRO y después la prueba de Allen de Hand Surgery Resource.';exit 2;fi
im=$(cd "$(dirname "$1")" && pwd)/$(basename "$1")
al=$(cd "$(dirname "$2")" && pwd)/$(basename "$2")
cd "$(dirname "$0")/../.."
[[ "$(shasum -a 256 "$im"|cut -c1-64)" == "e96fac0639198166e312c90cea9b26bd75718cbe2999ab414b229cd46f6d8c0a" ]]
[[ "$(shasum -a 256 "$al"|cut -c1-64)" == "941a406e0ead08fec48cee558fed9eae74c7190dd8b5b6a799c81277539071fe" ]]
./mapa.sh
d=$(mktemp -d "$PWD/build/anatomia.XXXXXX")
echo "$d"
INSTANTS=11.5,12.1,12.6,13.5,14,14.5,15,15.5,16,16.4 build/Mapa.app/Contents/MacOS/Mapa "$im" >"$d/im.jsonl"
INSTANTS=1.75,2,2.25,13.75,14,14.25,17.75,18,18.25,21.75,22,22.25,29.75,30,30.25,33.75,34,34.25 build/Mapa.app/Contents/MacOS/Mapa "$al" >"$d/al.jsonl"
INSTANTS=1.25,1.5,1.75,3.75,4,4.25,5.75,6,6.25,7.75,8,8.25,9.75,10,10.25,14.75,15,15.25 build/Mapa.app/Contents/MacOS/Mapa "$im" >"$d/im2.jsonl"
INSTANTS=14.75,15,15.25,15.75,16,16.25,19.75,20,20.25,30.75,31,31.25,31.75,32,32.25,34.75,35,35.25 build/Mapa.app/Contents/MacOS/Mapa "$al" >"$d/al2.jsonl"
python3 Research/Optica/anotaciones.py "$d"
