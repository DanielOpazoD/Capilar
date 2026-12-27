set -eo pipefail
. ./entorno.sh
export PYTHONPATH="$D:$PYTHONPATH"
for t in 173 deriva estres;do
 "$P" -Bu preparar.py "$t" >"$W/preparar-$t.log" 2>&1 &
 jobs191="$jobs191 $!"
done
for j in $jobs191;do wait $j;done
