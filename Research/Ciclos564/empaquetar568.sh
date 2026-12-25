#!/bin/bash
# Prueba en una carpeta vacía, sin acceder a fotogramas de entrenamiento.
set -eo pipefail
cd "$(dirname "$0")"
source ./entorno.sh
base="$PWD"
out="$(cd ../../../outputs && pwd)"
name=Capilar-564-568
git -C ../.. archive --prefix="$name/" --format=zip --output="$out/$name.zip" HEAD \
  Research/Ciclos564 Research/Ciclos558 Research/Ciclos552 Research/Ciclos546 Research/Huella545/'*.py' \
  Research/Ciclos540/'*.py' Research/Ciclos540/{Contacto541.npz,Desarrollo544.json,Plan544.md,Criterios544.md,Sello544.json,Rojo542.npy,nube} \
  Research/Ciclos534/{Arboles538.npz,decision538.py,diagnostico538.py,identidad538.py,inferir537.py,lector538.py,malla535.py,metricas538.py,optica538.py,rutas538.py,sensor534.py,train537.py} \
  Research/Ciclos528/{optica528.py,tejido529.py} Capilar.xcodeproj iPhone Sources Resources Info.plist
unzip -tq "$out/$name.zip"
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
unzip -q "$out/$name.zip" -d "$tmp"
cd "$tmp/$name/Research/Ciclos564"
export PYTHONPATH="../Ciclos558:../Ciclos552:../Ciclos546:../Huella545:../Ciclos540:../Ciclos528:../Ciclos534"
"$P" -B -m unittest pruebas564 pruebas568
"$P" -Bu examen568.py repetir
for action in evaluar568 auditoria568 sondeo564 transferir568 bancoAnillo568 radios568 nativo568 visor568; do
  echo "$action"
  "$P" -B "$action.py" > "$tmp/$action.log"
done
for f in Resultados568.json Auditoria568.json Tomas568.csv Optica564.json Transferencia568.json Camara568.csv Anillo568.{csv,json} Radios568.{csv,json} Nativo568.{csv,json} Capilar568.html;do
  cmp "$base/$f" "$f"
done
echo "Tablas, visor y ejemplos reproducidos."
unzip -oq "$out/$name.zip" -d "$out"
for f in Capilar568.html Tomas568.csv Camara568.csv Nativo568.csv;do cp "$f" "$out/$f";done
ls -lh "$out/$name.zip"
