cap528="$PWD"
cd ../Ciclos522 || return 1
. ./entorno.sh || return 1
cd "$cap528" || return 1
export PYTHONPATH="$cap528:$PYTHONPATH"
export Z22="$cap528/../../build/ciclos528"
export OPENCV_FFMPEG_THREADS=1
