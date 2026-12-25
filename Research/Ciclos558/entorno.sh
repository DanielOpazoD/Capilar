cap558="$PWD"
cd ../Ciclos552 || return 1
. ./entorno.sh || return 1
cd "$cap558" || return 1
export PYTHONPATH="$cap558:$PYTHONPATH"
export B="$PWD/../../build/ciclos558"
export N="$B/nube"
export OPENCV_FFMPEG_THREADS=1
