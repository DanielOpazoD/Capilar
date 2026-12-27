#!/bin/bash
# Variantes sintéticas del ejemplo lento. Salida en el directorio de trabajo.
set -euo pipefail
src="$(cd "$(dirname "$0")/../.." && pwd)/iPhone/Fixtures/Lento.mp4"
mkdir bordes
make_case() {
  local name=$1
  shift
  ffmpeg -nostdin -loglevel error -i "$src" "$@" "bordes/$name.mp4"
}
for n in 900 901; do make_case "cuadros$n" -frames:v "$n" -c:v copy; done
make_case 'negro' -vf tpad=start=9:color=black -c:v libx264 -crf 12 -threads 2
make_case 'desfase' -output_ts_offset 0.14 -c:v copy
make_case 'rotado' -c:v copy -metadata:s:v:0 rotate=90
make_case 'variable' -vf 'setpts=PTS+floor(N/12)/(36*TB)' -fps_mode vfr -c:v libx264 -crf 12 -threads 2
make_case '120fps' -vf 'setpts=0.3*PTS' -r 120 -c:v libx264 -crf 12 -threads 2
make_case '240fps' -vf 'setpts=0.15*PTS' -r 240 -c:v libx264 -crf 12 -threads 2
# El audio hace que duración total × fps no sea el número de imágenes.
make_case 'audio' -f lavfi -i anullsrc=r=48000:cl=mono -t 32.3 -c:v copy -c:a aac
make_case 'audio1' -f lavfi -i anullsrc=r=48000:cl=mono -t 31.30556 -c:v copy -c:a aac
# Un par de PTS separados menos de 12 ms al final de una pista de 36 fps.
make_case 'rafaga' -vf "setpts='if(eq(N,1100),PTS-0.022/TB,PTS)'" -enc_time_base:v 1:3600 -fps_mode passthrough -c:v libx264 -crf 12 -threads 2
