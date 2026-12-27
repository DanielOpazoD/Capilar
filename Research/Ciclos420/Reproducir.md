# Reproducir el ensayo 420–424

## Paquete descargado

Abrir Capilar424.html en el navegador. Funciona sin conexión. Para repetir la contabilidad, la auditoría y la generación del laboratorio desde las tablas de salida, extraer una copia del ZIP y ejecutar con Python 3.12 y NumPy, sin desactivar aserciones.

```bash
python3 -B verificar420.py
python3 -B metricas424.py
python3 -B auditoria424.py
python3 -B errores424.py
python3 -B panel424.py
python3 -B -m unittest pruebas422 pruebasPolitica424 pruebas423 pruebas424
```

Para comprobar la vista interactiva en distintos anchos se necesitan Node, Playwright y Chrome. La variable SCREENSHOTS puede indicar un directorio existente para las capturas.

```bash
node navegador424.cjs Capilar424.html
```

Cada fila de Evaluacion424.csv es una toma. T es el cruce programado en segundos desde la retirada, vacío en controles. El indicador valid señala disponibilidad del perfil óptico. Las columnas con terminaciones _side, _t y _at representan lado, cifra e instante de confirmación en segundos desde el inicio del video. Lado −1 significa menos de 8 s y 1 significa prolongado. Se usa 0 para lado incierto de lectores históricos y vacío para abstenciones. La distribución interna no es una cifra confirmada. La columna rival estima evidencia contra una detención en el modelo de 411.

Los nombres base, principal, revisada, anterior, previa, v388, ultima, referencia, prev406, prev412, prev418 y final corresponden a 334R, 364, 370R, 376, 382, 388, 394, 400, 406, 412, 418 y 424. Los campos sinAncla y sinExperto son comparaciones de sensibilidad de la política. En el JSON de resultados valid cuenta cifras después del cruce. joint exige además el lado correcto y error menor de 0,5 s. useful incluye la categoría prolongada correcta. fp suma los controles respondidos y las confirmaciones anteriores al cruce. Las diferencias por archivo se encuentran en changes y en Alertas424.csv. Las cifras medidas por ambos métodos se comparan en errors, con la referencia en primer lugar. Los intervalos de las diferencias se calculan con 10.000 remuestreos de las manos dentro de serie y banda.

## Repositorio de investigación

La lectura de videos completos requiere el árbol histórico y los preparativos de [414–418](../Ciclos414/Reproducir.md). El paquete incluye los pesos de esta ronda. La reproducción no solicita recursos de Google Cloud. El material de desarrollo reproducido necesita los archivos previos de trabajo. Se debe usar otra copia para evitar sobrescribir datos originales con resultados de un códec o plataforma distintos.

```bash
cd Research/Ciclos420
source ./entorno.sh
mkdir -p "$Z/nube"
"$P" -B -c "from lector424 import verify; verify()"
"$P" -B datos420.py
bash velocidad424.sh render
bash velocidad424.sh extract
bash simular424.sh render
"$P" -Bu pruebas424b.py --audit
"$P" -Bu pruebas424b.py --speed
"$P" -Bu pruebas424b.py --full-yuv
"$P" -Bu pixeles424b.py
bash simular424.sh capture
bash simular424.sh profiles
"$P" -Bu desarrollo424.py prep fit
"$P" -Bu mezcla420.py
"$P" -Bu desarrollo424.py eval
"$P" -B -c "from lector424 import verify; verify()"
"$P" -Bu diagnostico424.py
"$P" -Bu evaluar424.py
"$P" -B auditoria424.py
"$P" -B capas421.py
"$P" -B canales421.py
"$P" -B panel424.py
"$P" -B -m unittest pruebas420 pruebasVelocidad424 pruebas422 pruebasPolitica424 pruebas423 pruebas424b pruebas424
```

Para un video autorizado, definir MOV con su ruta y ejecutar `"$P" -Bu lector424.py --video "$MOV"`. El lector experimental analiza una sola grabación de forma retrospectiva. El origen del simulador se usa únicamente para evaluar.

[Diseño del banco](Diseno424b.md) · [Tríos de velocidad](Velocidad424.md) · [Entrenamiento en GPU](nube/README.md) · [Errores compartidos](Compartido423.md)

## Huellas y alcance

Los archivos de resultados y las comprobaciones por píxel pertenecen al entorno original. Se usa el sello ya incluido para verificar la prueba histórica. En una reproducción desde cero, si cambia una huella por diferencias de biblioteca o de redondeo, guardar la reproducción en una carpeta independiente e investigar la diferencia. El comando de sellado crea un archivo nuevo y nunca sustituye el de la corrida original.

El paquete incorpora en nube/fuentes el módulo de combinación de datos de 414 para verificar su huella sin el árbol completo. El resumen de la nube no incluye permisos ni credenciales. Las columnas gap8 y gapEnd del conjunto miden puntos porcentuales del déficit por encima de diez, en el segundo 8 y en el promedio de las últimas dos ventanas. El signo negativo favorece un cruce. loss417 estima la posibilidad de perder la diferencia entre una recuperación y su control en los píxeles. La predicción de pérdida está disponible aun si no se confirma el cruce. Si falla el seguimiento se abstiene el lector.

La columna conjunto_anchored muestra el tiempo anclado. conjunto_clockEffect cuantifica cuánto varía al cambiar el reloj previo de medio segundo antes a medio segundo después. conjunto_weakEvent es la menor puntuación de evento en esas dos intervenciones y el original. La red espacial usa 13 zonas del mismo video. shared423 es un estimador independiente basado en rasgos ópticos que favorece el cruce cuanto más alto es. El archivo de curvas permite comparar la mediana de las lecturas, la referencia del simulador y los votos por zona. Las pruebas de sustitución usan exclusivamente el banco histórico 418. Los resultados de desarrollo requieren sus matrices sin comprimir y los materiales intermedios de las rondas anteriores, incluidos los de 414.
