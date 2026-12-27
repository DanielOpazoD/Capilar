cap504="$PWD"
cd ../Ciclos498 || return 1
. ./entorno.sh || return 1
cd "$cap504" || return 1
export PYTHONPATH="$cap504:$PYTHONPATH"
export Z18="$cap504/../../build/ciclos504"
export OPENCV_FFMPEG_THREADS=1
