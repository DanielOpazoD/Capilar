set -eo pipefail
. ./entorno.sh
for t in 173 deriva estres;do
 "$P" -Bu generar.py "$t" >"$W/$t.log" 2>&1 &
 jobs239="$jobs239 $!"
done
for j in $jobs239;do wait $j;done
