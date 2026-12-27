set -eu
K=$1
while ! test -s "r$K/Errores.json"; do sleep 3; done
{
 "$P" -B mensajes90.py "$K" "$2"
 "$P" -B - "$K" <<'PY'
import json,sys
d=json.load(open('r'+sys.argv[1]+'/Errores.json'))
print('Promedio de voto neural de cruce antes de política, en '+str(len(d))+' grupos simulados')
for name,i in zip(['corta','detenida corta','larga','detenida larga','nulo','activo','corta rebote','larga rebote','detenida destello','detenida cromática'],range(10)):
    row=d[str(i)]
    print(name,round(row['meanVote'],3),'válidas/aciertos/falsos',row['current'])
PY
} | bash consulta.sh "$((K+1))"
