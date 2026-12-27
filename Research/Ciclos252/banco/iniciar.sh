set -eo pipefail
. ./entorno.sh
for t in 173 deriva estres;do
 "$P" -Bu generar.py "$t" >"$W/$t.log" 2>&1 &
 jobs257="$jobs257 $!"
done
for j in $jobs257;do wait $j;done
