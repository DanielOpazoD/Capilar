cap498="$PWD"
cd ../Ciclos492 || return 1
. ./entorno.sh || return 1
cd "$cap498" || return 1
export PYTHONPATH="$cap498:$PYTHONPATH"
export Z17="$cap498/../../build/ciclos498"
export OPENCV_FFMPEG_THREADS=1
