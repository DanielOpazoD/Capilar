#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/../.."
d=build/estabilidad
mkdir -p "$d"
swiftc -O -wmo Sources/{Signal,Stability}.swift Research/Estabilidad/Laboratorio.swift -o "$d/Laboratorio"
"$d/Laboratorio" > "$d/laboratorio.csv"
python3 - <<'PY'
import csv, statistics, collections
rows=list(csv.DictReader(open('build/estabilidad/laboratorio.csv')))
assert len(rows)==624 and all(None not in r for r in rows)
for e in ('0.000000','0.020000'):
    a=[r for r in rows if r['ruido']==e]
    for k in ('cruce_s','ajuste_s'):
        errors=[abs(float(r[k])-float(r['real_s'])) for r in a if r[k]]
        print(e,k,len(errors),round(statistics.mean(errors),4))
    print(collections.Counter(r['estado'] for r in a),'fuera antes/después',
          *[sum(int(r[k] or 0) for r in a) for k in ('fuera_tolerancia','puntual_fuera')])
assert all(r['puntual_fuera']!='1' for r in rows)
PY
