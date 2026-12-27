#!/bin/bash
set -e
cd "$(dirname "$0")"
source ./entorno.sh
for tag in desarrollo examen replica;do
 "$P" -Bu mapas484.py cache 484 "$tag"
 "$P" -Bu mapas484.py map 484 "$tag"
done &
mapa=$!
"$P" -Bu contacto484.py desarrollo examen replica &
old=$!
for tag in desarrollo examen replica;do
 until test -s "$Z14/superficie484$tag.json";do sleep 3;done
 "$P" -Bu optica484.py "$tag"
done &
luz=$!
for tag in desarrollo examen replica;do
 until grep -s -q "$tag ok" "$Z14/profiles.log";do sleep 3;done
 "$P" -Bu preparar484.py "$tag"
done
wait "$mapa"
wait "$luz"
wait "$old"
