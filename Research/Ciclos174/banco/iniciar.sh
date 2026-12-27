set -eo pipefail
. ./entorno.sh
for t in 173 deriva estres;do
 "$P" -Bu generar.py "$t" >"$W/$t.log" 2>&1 &
 jobs179="$jobs179 $!"
done
for j in $jobs179;do wait $j;done
