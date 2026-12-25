cap522="$PWD"
cd ../Ciclos516 || return 1
. ./entorno.sh || return 1
cd "$cap522" || return 1
export PYTHONPATH="$cap522:$PYTHONPATH"
export Z21="$cap522/../../build/ciclos522"
export OPENCV_FFMPEG_THREADS=1
