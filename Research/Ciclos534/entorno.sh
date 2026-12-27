cap534="$PWD"
cd ../Ciclos528 || return 1
. ./entorno.sh || return 1
cd "$cap534" || return 1
export PYTHONPATH="$cap534:$PYTHONPATH"
export Z23="$cap534/../../build/ciclos534"
export OPENCV_FFMPEG_THREADS=1
