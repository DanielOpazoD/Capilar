# Reproducir el ensayo 414–418

## Paquete descargado

Abrir Capilar418.html en el navegador. Funciona sin conexión. Para repetir la contabilidad, la auditoría y la generación del laboratorio desde las tablas de salida, extraer una copia del ZIP y ejecutar con Python 3.12 y NumPy, sin desactivar aserciones.

```bash
python3 -B verificar414.py
python3 -B metricas418.py
python3 -B auditoria418.py
python3 -B panel418.py
python3 -B -m unittest pruebas416 pruebas417 pruebas418
```

Para comprobar la vista interactiva en distintos anchos se necesitan Node, Playwright y Chrome. La variable SCREENSHOTS puede indicar un directorio existente para las capturas.

```bash
node navegador418.cjs Capilar418.html
```

Cada fila de Evaluacion418.csv es una toma. T es el cruce programado en segundos desde la retirada, vacío en controles. El indicador valid señala disponibilidad del perfil óptico. Las columnas con terminaciones _side, _t y _at representan lado, cifra e instante de confirmación en segundos desde el inicio del video. Lado −1 significa menos de 8 s y 1 significa prolongado. Se usa 0 para lado incierto de lectores históricos y vacío para abstenciones. La distribución interna no es una cifra confirmada. La columna rival estima evidencia contra una detención en el modelo de 411.

Los nombres base, principal, revisada, anterior, previa, v388, ultima, referencia, prev406, prev412 y final corresponden a 334R, 364, 370R, 376, 382, 388, 394, 400, 406, 412 y 418. Los campos sinResiduo y sinPerdida son comparaciones de sensibilidad de la política. En el JSON de resultados valid cuenta cifras después del cruce. joint exige además el lado correcto y error menor de 0,5 s. useful incluye la categoría prolongada correcta. fp suma los controles respondidos y las confirmaciones anteriores al cruce. Las diferencias por archivo se encuentran en changes y en Alertas418.csv. Las cifras medidas por ambos métodos se comparan en errors, con la referencia en primer lugar. Los intervalos de las diferencias se calculan con 10.000 remuestreos de las manos dentro de serie y banda.

## Repositorio de investigación

La lectura de videos completos requiere el árbol histórico y los preparativos de [408–412](../Ciclos408/Reproducir.md). El paquete incluye los pesos de esta ronda. La reproducción no solicita recursos de Google Cloud. El material de desarrollo reproducido necesita los archivos previos de trabajo. Se debe usar otra copia para evitar sobrescribir datos originales con resultados de un códec o plataforma distintos.

```bash
cd Research/Ciclos414
source ./entorno.sh
mkdir -p "$Y/nube"
"$P" -B -c "from lector418 import verify; verify()"
bash trios415.sh render
bash trios415.sh extract
"$P" -B datos414.py
bash velocidad418.sh render
bash velocidad418.sh extract
bash simular418.sh render
"$P" -Bu pruebas418b.py --audit
"$P" -Bu pruebas418b.py --speed
"$P" -Bu pruebas418b.py --full-yuv
"$P" -Bu pixeles418b.py
bash simular418.sh capture
bash simular418.sh profiles
"$P" -Bu desarrollo418.py prep fit
"$P" -Bu contraste416.py
"$P" -Bu desarrollo418.py eval
"$P" -B -c "from lector418 import verify; verify()"
"$P" -Bu diagnostico418.py
"$P" -Bu evaluar418.py
"$P" -B auditoria418.py
"$P" -B inversion418.py
"$P" -B panel418.py
"$P" -B -m unittest pruebas414 pruebas415 pruebas416 pruebas417 pruebas418b pruebas418
```

Para un video autorizado, definir MOV con su ruta y ejecutar `"$P" -Bu lector418.py --video "$MOV"`. El lector experimental analiza una sola grabación de forma retrospectiva. El origen del simulador se usa únicamente para evaluar.

[Diseño del banco](Diseno418b.md) · [Tríos de entrenamiento](Formas415.md) · [Entrenamiento en GPU](nube/README.md) · [Pérdida óptica](Perdida417.md)

## Huellas y alcance

Los archivos de resultados y las comprobaciones por píxel pertenecen al entorno original. Se usa el sello ya incluido para verificar la prueba histórica. En una reproducción desde cero, si cambia una huella por diferencias de biblioteca o de redondeo, guardar la reproducción en una carpeta independiente e investigar la diferencia. El comando de sellado crea un archivo nuevo y nunca sustituye el de la corrida original.

El paquete incorpora en nube/fuentes el módulo de combinación de datos de 408 para verificar su huella sin el árbol completo. El resumen de la nube no incluye permisos ni credenciales. Las columnas gap8 y gapEnd del conjunto miden puntos porcentuales del déficit por encima de diez, en el segundo 8 y en el promedio de las últimas dos ventanas. El signo negativo favorece un cruce. loss417 estima la posibilidad de perder la diferencia entre una recuperación y su control en los píxeles. La predicción de pérdida está disponible aun si no se confirma el cruce. Si falla el seguimiento se abstiene el lector.
