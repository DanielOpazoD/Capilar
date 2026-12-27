# Capilar 188 · Ventanas de color cada 125 ms

[Extracción](extraer188.py) · [Control de registro](piloto188.py) · [Verificación de datos](auditar188.py)

## Qué se observa

Se estudia el reto de 6 a menos de 8 s. Para cada MP4 con seguimiento se conservan las 38 observaciones del lector anterior y se intercalan 37 observaciones nuevas. Cada ventana intermedia promedia fotogramas decodificados del video original sobre 250 ms. Los cierres se separan 125 ms, desde 0,625 hasta 9,875 s respecto de la retirada estimada. Por construcción existe solapamiento. Aumentar la densidad de la lectura no duplica el número de observaciones independientes.

El extractor obtiene la referencia de reposo de la misma toma y registra las 150 posiciones. Son 127 puntos de tejido, ocho puntos periféricos y quince proximales. Las ventanas intermedias arrancan de la posición del centro temporal precedente y se ajustan por flujo óptico sobre el relieve local. Se conserva la referencia de reposo original para calcular el cambio de densidad óptica. La salida tiene 75 filas y 66 variables por toma. Primero figuran las dos referencias con sus medianas RGB, desviaciones absolutas medianas y calidad media. Siguen las 13 zonas con tres canales de color y calidad. La fila 0 procede de la serie histórica y la fila 1 es intermedia.

Esta etapa calcula nuevos perfiles para contrastar la segunda fase temporal de las redes. El lector usa seguimiento retrospectivo. Una diferencia numérica detectable en un perfil no implica que el evento se pueda identificar con ese prefijo.

## Cómo se detectó una diferencia anticipada

Antes de analizar el rendimiento se inspeccionó el registro en tres manos del nuevo reto 191. En el [piloto de registro](Piloto.json) de la mano 9500002, tomas 4 y 5, la ventana 35 cerraba a los 10,133 s de película. Un primer ensayo interpolaba la geometría entre dos centros adyacentes. El centro posterior ya podía ver un fotograma diferente. La diferencia máxima de sus coordenadas fue de 0,01496 píxeles y produjo una separación de 0,003416 en los perfiles de la ventana, aunque el color observado hasta ese cierre era el mismo.

Dos intervenciones eliminaron esta diferencia. Primero se fijaron las coordenadas de la segunda toma a las calculadas en la primera, solo para aislar la causa. Después se usó el anclaje precedente en cada video por separado. Esta segunda regla se aplicó a todos los casos definitivos. Cada película se procesa de forma independiente. Se descartó la caché preliminar de 191. Este piloto técnico usó imágenes del examen antes de puntuar, sin consultar decisiones ni ajustar umbrales. La comprobación no establece causalidad en todas las tomas, porque el atlas original depende de la segmentación y del seguimiento retrospectivo.

## Reproducción desde la raíz de Capilar

Se necesitan MP4, atlas históricos y el entorno del repositorio local. Mantener el dispositivo del registro histórico en el Mac para que coincida la geometría.

```sh
cd Research/Ciclos168
. ./entorno.sh
cd ../Ciclos186/ventanas
export PYTHONPATH="$PWD:$PWD/../../Ciclos180:$PWD/../../Ciclos174:$PYTHONPATH"
export P="$PWD/../../../build/r63/verificar/.venv/bin/python"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
unset DEVICE67
"$P" -B piloto188.py
"$P" -B extraer188.py 149 155 161 167 191
"$P" -B auditar188.py 149 155 161 167 191
```

Los resultados se guardan en build/ciclos186/ventanas por campaña. Los archivos NPZ incluyen x y keys en el orden de los perfiles con seguimiento del reto. La caché de extracción corregida se llama retardo. Para una comprobación independiente se debe usar un directorio de construcción nuevo. El programa [anticipar.py](anticipar.py) permite calcular el 191 mientras se completan sus videos. En la evaluación se conserva la ausencia de medición de los fallos de seguimiento.

El control de 149 incluye además una comparación descriptiva opcional con la geometría interpolada del piloto si existe el archivo 149interpolado.npz. El archivo auxiliar se puede regenerar con [control149.py](control149.py). La opción posterior de intermedio se reserva para ese control. El archivo definitivo 149.npz usa siempre la geometría precedente.

## Controles sobre los datos de desarrollo

En la [campaña 149](Auditoria149.json) se registraron 768 videos. Las 38 ventanas originales de cada uno reproducen exactamente los perfiles históricos. Las 28.416 observaciones añadidas difieren de la media aritmética de sus vecinas. Al retirar la coordenada futura, la mediana del cambio absoluto por variable en estas observaciones fue 0,00859 y el percentil 95 fue 0,17506. El cambio medido en perfiles no equivale a un cambio de la fecha del T90.

Se [releyeron tres MP4](Relectura149.json) sin consultar la caché de ventanas intermedias. Las nuevas matrices coincidieron exactamente con las almacenadas. El programa [repetir188.py](repetir188.py) toma el primer perfil, el central y el último de cada campaña indicada.

La [comparación específica de la geometría](Comparacion149.json) abarca las 384 parejas de recuperación y detención de la campaña 149. En 30 parejas las coordenadas interpoladas producían diferencias de perfil antes de que la ventana incluyera el primer fotograma distinto. Las ventanas originales de 250 ms y las intermedias con anclaje precedente tuvieron cero anticipaciones de este tipo en las mismas 384 parejas. Es un control de consistencia del registro. Aquí no se evaluó la decisión de emitir una cifra. Para repetirlo se necesitan ambos archivos de la campaña y [comparar149.py](comparar149.py).

## Comprobación de datos del 191

En el [reto lento de 191](Auditoria191.json) pasaron el registro 764 de 768 videos. Sus 28.268 nuevas ventanas difieren de la media de las dos vecinas y las 38 ventanas heredadas por video coinciden exactamente con los datos originales. Se [volvieron a extraer tres videos](Relectura191.json) sin caché, con diferencia máxima cero. La auditoría independiente de primera diferencia del [banco](../banco/README.md) cubre las parejas de perfusión, iluminación y cámara. El control técnico del piloto no elimina la posible influencia de la iluminación futura a través del registro retrospectivo.

## Serie completa

| Campaña | Perfiles de 768 MP4 | Ventanas intermedias |
|---|---:|---:|
| [149](Auditoria149.json) | 768 | 28.416 |
| [155](Auditoria155.json) | 754 | 27.898 |
| [161](Auditoria161.json) | 756 | 27.972 |
| [167](Auditoria167.json) | 760 | 28.120 |
| [191](Auditoria191.json) | 764 | 28.268 |
| Total | 3.802 | 140.674 |
