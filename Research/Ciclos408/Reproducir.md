# Reproducir el ensayo 408–412

## Paquete descargado

Abrir Capilar412.html en el navegador. Funciona sin conexión. Para repetir la contabilidad, la auditoría y la generación del laboratorio desde las tablas de salida, extraer una copia del ZIP y ejecutar con Python 3.12 y NumPy, sin desactivar aserciones.

```bash
python3 -B verificar408.py
python3 -B metricas412.py
python3 -B auditoria412.py
python3 -B panel412.py
python3 -B -m unittest pruebas410 pruebas411 pruebas412
```

Para comprobar la vista interactiva en distintos anchos se necesitan Node, Playwright y Chrome. La variable SCREENSHOTS puede indicar un directorio existente para las capturas.

```bash
node navegador412.cjs Capilar412.html
```

Cada fila de Evaluacion412.csv es una toma. T es el cruce programado en segundos desde la retirada, vacío en controles. El indicador valid señala disponibilidad del perfil óptico. Las columnas con terminaciones _side, _t y _at representan lado, cifra e instante de confirmación en segundos desde el inicio del video. Lado −1 significa menos de 8 s y 1 significa prolongado. Se usa 0 para lado incierto de lectores históricos y vacío para abstenciones. La distribución interna no es una cifra confirmada. La columna rival estima evidencia contra una detención en el modelo de 411.

Los nombres base, principal, revisada, anterior, previa, v388, ultima, referencia, prev406 y final corresponden a 334R, 364, 370R, 376, 382, 388, 394, 400, 406 y 412. Los campos sinTiempo y sinRival son comparaciones de sensibilidad de la política. En el JSON de resultados valid cuenta cifras después del cruce. joint exige además el lado correcto y error menor de 0,5 s. useful incluye la categoría prolongada correcta. fp suma los controles respondidos y las confirmaciones anteriores al cruce. Las diferencias por archivo se encuentran en changes y en Alertas412.csv. Las cifras medidas por ambos métodos se comparan en errors, con la referencia en primer lugar. Los intervalos de las diferencias se calculan con 10.000 remuestreos de las manos dentro de serie y banda.

## Repositorio de investigación

La lectura de videos completos requiere el árbol histórico y los preparativos de [402–406](../Ciclos402/Reproducir.md). El paquete incluye los pesos de esta ronda. La reproducción no solicita recursos de Google Cloud. El material de desarrollo reproducido necesita los archivos previos de trabajo. Se debe usar otra copia para evitar sobrescribir datos originales con resultados de un códec o plataforma distintos.

```bash
cd Research/Ciclos408
source ./entorno.sh
mkdir -p "$W/nube"
"$P" -B -c "from lector412 import verify; verify()"
bash trios408.sh render
bash trios408.sh extract
"$P" -B datos408.py
bash velocidad412.sh render
bash velocidad412.sh extract
bash simular412.sh render
"$P" -Bu pruebas412b.py --audit
bash simular412.sh capture
bash simular412.sh profiles
"$P" -Bu desarrollo412.py prep fit eval
"$P" -Bu extension410.py export
"$P" -B -c "from lector412 import verify; verify()"
"$P" -Bu diagnostico412.py
"$P" -Bu evaluar412.py
"$P" -B auditoria412.py
"$P" -B panel412.py
"$P" -B -m unittest pruebas408t pruebas409 pruebas410 pruebas411 pruebas412b pruebas412
```

Para un video autorizado, definir MOV con su ruta y ejecutar `"$P" -Bu lector412.py --video "$MOV"`. El lector experimental analiza una sola grabación de forma retrospectiva. El origen del simulador se usa únicamente para evaluar.

[Diseño del banco](Diseno412b.md) · [Tríos de entrenamiento](Trios408.md) · [Entrenamiento en GPU](nube/README.md) · [Comparación con detención](Rival411.md)
