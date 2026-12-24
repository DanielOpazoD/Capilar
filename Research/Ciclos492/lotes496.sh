#!/bin/bash
set -eo pipefail
cd "$(dirname "$0")"
source ./entorno.sh
tags=(desarrollo examen replica extra)
run() { "$P" -Bu puente496.py "$@"; }
esperar() {
    for ((i=0;i<1000;i++)); do
        if test -s "$1"; then return 0; fi
        sleep 3
    done
    echo "Falta $1" >&2
    return 1
}
(
    for tag in "${tags[@]}"; do
        run mapas490 cache "$tag"
        run mapas490 map "$tag"
    done
) &
mapa=$!
run contacto490 "${tags[@]}" &
contacto=$!
run trayectoria490 "${tags[@]}" &
track=$!
(
    for tag in "${tags[@]}"; do
        esperar "$Z16/superficie490$tag.json"
        run optica490 "$tag"
    done
) &
light=$!
(
    for tag in "${tags[@]}"; do
        for ((i=0;i<1000;i++)); do
            if grep -s -q "$tag ok" "$Z16/profiles.log"; then break; fi
            sleep 3
        done
        grep -q "$tag ok" "$Z16/profiles.log"
        run preparar490 "$tag"
    done
) &
prepare=$!
run observar490 zonas "${tags[@]}" > "$Z16/zonas.log" &
zones=$!
run observar490 unir "${tags[@]}" > "$Z16/unir.log" &
combine=$!
for tag in "${tags[@]}"; do
    for file in 490 optica490 contacto490;do esperar "$Z16/$file$tag.json";done
    run historico490 "$tag"
    esperar "$Z16/trayectoria490$tag.json"
    run historico486 "$tag"
done
for job in "$mapa" "$contacto" "$track" "$light" "$prepare" "$zones" "$combine";do wait "$job";done
