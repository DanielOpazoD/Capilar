cap516="$PWD"
cd ../Ciclos510 || return 1
. ./entorno.sh || return 1
cd "$cap516" || return 1
export PYTHONPATH="$cap516:$PYTHONPATH"
export Z20="$cap516/../../build/ciclos516"
export OPENCV_FFMPEG_THREADS=1
