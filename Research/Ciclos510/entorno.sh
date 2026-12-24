cap510="$PWD"
cd ../Ciclos504 || return 1
. ./entorno.sh || return 1
cd "$cap510" || return 1
export PYTHONPATH="$cap510:$PYTHONPATH"
export Z19="$cap510/../../build/ciclos510"
export OPENCV_FFMPEG_THREADS=1
