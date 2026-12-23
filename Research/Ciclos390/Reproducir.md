# Reproducción de Capilar 390–394

## Desde el paquete

El laboratorio Capilar394.html se abre localmente sin servidor. Los selectores de mano e intervenciones son controles de visualización. Ningún resultado del lector utiliza esos campos. La tabla permite examinar por qué cambia una métrica al incluir otras condiciones. Los datos son exclusivamente simulados.

En una copia del paquete, con Python 3.12, NumPy y las aserciones activas, se pueden comprobar las huellas de los pesos y recalcular los resúmenes y las curvas del panel desde las lecturas conservadas. No se requiere acceso a Google Cloud. No se incluyen los MP4 ni los repositorios y pesos históricos.

```bash
python3 -B verificar393.py
python3 -B pruebas390.py
python3 -B pruebas391.py
python3 -B pruebas392.py
python3 -B metricas394.py
python3 -B contrastes390.py
python3 -B auditoria394.py
python3 -B pruebas394.py
python3 -B reloj394b.py
python3 -B pruebas394b.py
python3 -B panel394.py
```

Con Swift instalado se puede ejecutar además paridad391.py. Con Node, Playwright y Chrome, ejecutar `node navegador394.cjs`. La variable SCREENSHOTS admite un directorio para las capturas.

## Desde el repositorio y los videos

Empezar en Research/Ciclos390 con el entorno local de [384](../Ciclos384/Reproducir.md) completo. Se utilizan las carpetas de trabajo históricas desde 342 y los entornos y modelos anteriores. Para repetir todo, usar una copia separada y un directorio build/ciclos390 inicialmente vacío. No sustituir los pesos suministrados. El material en [390](Diseno390.md), [391](Color391.md) y [392](Referencia392.md) describe las pruebas de captura. La reproducción desde píxeles depende del decodificador y del dispositivo de inferencia.

```bash
source ./entorno.sh
mkdir -p "$Z/nube"
"$P" -Bu datos393.py historical
"$P" -Bu datos393.py
"$P" -Bu previos393.py
"$P" -Bu inferir393.py
"$P" -Bu pruebas393.py
"$P" -Bu desarrollo394.py prepare
"$P" -Bu desarrollo394.py
"$P" -Bu lector394.py
bash simular390.sh render
"$P" -Bu pruebas390.py --audit
bash simular390.sh capture
bash simular390.sh profiles
"$P" -Bu evaluar394.py
"$P" -Bu contrastes390.py
"$P" -Bu auditoria394.py
"$P" -Bu rechazo394.py
"$P" -Bu limite394.py
"$P" -Bu pruebas394.py
"$P" -Bu panel394.py
```

La verificación exige que los archivos y datos coincidan con las huellas originales. Si una nueva generación o un cambio de plataforma rompe la igualdad, conservar la diferencia como una ejecución distinta. El entrenamiento puede revisarse en [393](nube/README.md). La orquestación temporal de la cuenta de nube, sus identificadores y las credenciales se mantienen fuera del paquete.

El lector para un archivo local se ejecuta con `"$P" -Bu lector394.py --video "$MOV"` tras definir MOV con una ruta autorizada. Se requiere el repositorio completo. No se procesa material real en la nube. El algoritmo de laboratorio trabaja retrospectivamente sobre una ventana de hasta 9,90 s desde la primera retirada estimada. La rutina de recortes cortos puede emitir un diagnóstico de seguimiento sin asignar un T90.

## Lectura de los resultados

Evaluacion394.csv conserva cada intento. T es el cruce de referencia, vacío en los controles. start es la retirada real del simulador y origin la detectada. valid indica que existe perfil de color, no que se haya entregado una cifra. Los perfiles inválidos tienen salidas auxiliares de relleno que no deben interpretarse. Las columnas terminadas en _side muestran la categoría. El valor −1 corresponde a menos de 8 s, 1 a 8 s o más, 0 a incertidumbre de categoría y la celda vacía a abstención. El tiempo interno está en _t y el instante absoluto de comprobación en _at. Los tiempos estimados anteriores al cruce se separan de las confirmaciones prematuras.

Las claves base, principal, revisada, anterior, previa, ultima y final corresponden a 334R, 364, 370R, 376, 382, 388 y 394. En Resultados394.json, valid cuenta las cifras comprobadas tras el cruce, joint requiere además lado correcto y error menor de 0,5 s, y useful también reconoce una clasificación prolongada correcta. Los campos new de cada tabla usan 334R como referencia. changes compara por archivo con cada versión y gate evalúa las reglas prefijadas. El remuestreo de 10.000 repeticiones mantiene las manos completas y los estratos de serie y lado de 8 s. Se omite un remuestreo de la media de error si no hay cifras en alguno de los dos lectores. Se informa el número efectivo de repeticiones.

En Curvas394.json los déficits target parten de la retirada real y los estimados prior y multi de la retirada encontrada. fit y stalled son reconstrucciones condicionales al cruce y a una detención. density corresponde a la mezcla exploratoria de tiempos del ajuste. La cifra final usa el reloj neuronal según la política prefijada. Auditoria394.json compara la ordenación de recuperaciones y detenciones en parejas con ambos perfiles disponibles, comprueba los casos en que se acierta y se rechaza a su control, y evalúa el reloj forzado entre 6 y menos de 8 s. En esta última prueba se fuerza la categoría corta para diagnosticar el reloj, sin usarla como acierto del programa.
