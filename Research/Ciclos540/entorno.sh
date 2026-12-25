cap540="$PWD"
cd ../Ciclos534 || return 1
. ./entorno.sh || return 1
cd "$cap540" || return 1
export PYTHONPATH="$cap540:$PYTHONPATH"
export Z24="$cap540/../../build/ciclos540"
export OPENCV_FFMPEG_THREADS=1
