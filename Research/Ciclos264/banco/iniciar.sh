set -eo pipefail
. ./entorno.sh
for t in 173 deriva estres;do
 "$P" -Bu generar.py "$t" >"$W/$t.log" 2>&1 &
 jobs269="$jobs269 $!"
done
for j in $jobs269;do wait $j;done
