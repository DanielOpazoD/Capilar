#!/bin/bash
set -e
cd "$(dirname "$0")"
source ./entorno.sh
for tag in desarrollo examen replica;do
 "$P" -Bu mapas474.py cache 478 "$tag"
 "$P" -Bu mapas474.py map 478 "$tag"
done &
mapa=$!
for tag in desarrollo examen replica;do
 until test -s "$Z13/superficie478$tag.json";do sleep 3;done
 "$P" -Bu optica478.py "$tag"
done &
luz=$!
for tag in desarrollo examen replica;do
 until grep -s -q "$tag ok" "$Z13/profiles.log";do sleep 3;done
 "$P" -Bu preparar478.py "$tag"
done
wait "$mapa"
wait "$luz"
