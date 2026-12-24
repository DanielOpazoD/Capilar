#!/bin/bash
set -eo pipefail
cd "$(dirname "$0")"
source ./entorno.sh
tags=(desarrollo examen replica extra)
esperar() {
   for ((i=0;i<900;i++)); do
      if test -s "$1"; then return 0; fi
      sleep 3
   done
   echo "No se creó $1" >&2
   return 1
}
(
  for tag in "${tags[@]}"; do
    "$P" -Bu mapas490.py cache 490 "$tag"
    "$P" -Bu mapas490.py map 490 "$tag"
  done
) &
mapa=$!
"$P" -Bu contacto490.py "${tags[@]}" &
old=$!
"$P" -Bu trayectoria490.py 490 "${tags[@]}" &
track=$!
(
  for tag in "${tags[@]}"; do
    esperar "$Z15/superficie490$tag.json"
    "$P" -Bu optica490.py "$tag"
  done
) &
light=$!
(
  for tag in "${tags[@]}"; do
    for ((i=0;i<900;i++)); do
       if grep -s -q "$tag ok" "$Z15/profiles.log"; then break;fi
       sleep 3
    done
    "$P" -Bu preparar490.py "$tag"
  done
) &
prepare=$!
for tag in "${tags[@]}"; do
  for file in 490 optica490 contacto490;do esperar "$Z15/$file$tag.json";done
  "$P" -Bu historico490.py "$tag"
  esperar "$Z15/trayectoria490$tag.json"
  "$P" -Bu historico486.py prepare "$tag"
  "$P" -Bu historico486.py infer "$tag"
done
for job in "$mapa" "$old" "$track" "$light" "$prepare";do wait "$job";done
