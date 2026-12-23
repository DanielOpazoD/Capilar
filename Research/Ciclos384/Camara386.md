# Capilar 386 · Cuánto del final se conserva al guardar el video

**Resultado de laboratorio.** Con un patrón sintético inmóvil y fases conocidas, las 13 señales de cámara previas a la compresión conservaron los ocho cruces y las ocho detenciones. El archivo H.264 alteró ambos. Una deriva artificial común del color bastó para volver a producir falsos cruces incluso en las señales directas. Conservar esas señales es prometedor, aunque por sí solo no resuelve la iluminación.

No encontramos un archivo temporal de calibración 340 de iPhone para este piloto. Una grabación MOV aislada carece de su pareja anterior a la compresión. Se usó el escritor y lector de la app en macOS con imágenes generadas. Queda pendiente reproducir la comparación con el teléfono y con tejido real. No se modificó la app. Los resultados son de un lector instrumental separado de los modelos de Capilar y de sus pruebas de promoción.

[Resultados y 32 registros](Camara386.json) · [Generador](Camara386.swift) · [Perfil compacto](Perfil386.swift) · [Comparador](camara386.py)

## Cómo se hizo

Se construyeron **16 estímulos únicos**. El ensayo cruzó dos tiempos teóricos al 90 % (6,4 y 7,6 s), dos formas (exponencial y suma de dos exponentes), dos amplitudes del cambio de verde (6 y 18 niveles) y dos desenlaces (recuperación continua y detención al 89,5 %). Cada secuencia tiene 360 fotogramas BGRA de 1080 × 1920 a 30 Hz. Una textura fija con pequeñas variaciones espaciales permite representar cambios medios inferiores a un nivel entero. El primer segundo representa el reposo, el segundo la compresión sin oclusión y los diez siguientes la recuperación. Se prescinde de anatomía, ruido de sensor, presión mecánica y movimiento. Solo se pretende aislar el camino de escritura y lectura.

Cada estímulo se codificó dos veces, con objetivos de 12 y 2 Mbit/s. Se comprobó que ambos ajustes recibieran las mismas 13 series directas. Los 32 MOV sumaron 11.520 cuadros emparejados entre origen y archivo. Se usaron `CaptureLab.Take`, `CaptureLab.Sample` y `DirectCapture` del proyecto. El desfase máximo medido fue 0 ms y se exigieron 13 regiones válidas en todos los cuadros. El registro de textura de la app se ejecutó como control de calidad. Para medir el mismo patrón inmóvil se usaron 13 cuadrados fijos de 27 × 27 píxeles, iguales antes y después. La prueba incluye la conversión de color, el codificador H.264, el contenedor MOV y el decodificador de macOS. El procesado de sensor del iPhone queda fuera.

Ambos canales recibieron las mismas marcas de fase, con retirada en el segundo 2. Cada uno obtuvo su propio R−G de reposo y compresión mediante la mediana del 80 % central de esas fases. Se normalizó cada zona entre ambos niveles. Se tomó la mediana de las 13 fracciones y el primer cuadro de una secuencia de ocho cuadros consecutivos al 90 % o más. Si falta amplitud suficiente se omite la lectura. Las etiquetas de T90 se usaron para puntuar después. El reloj y la geometría están dados de antemano, por lo que estos resultados no evalúan la detección del inicio ni la identidad anatómica.

## Qué perdió el MOV

| Entrada y ajuste solicitado | Recuperaciones con cruce detectado | Error <0,5 s | Error absoluto medio donde hubo cruce | Falsos cruces en controles |
|---|---:|---:|---:|---:|
| Antes del códec, estímulos únicos | 8/8 | 8/8 | 0,050 s | 0/8 |
| MOV, 12 Mbit/s | 5/8 | 0/8 | 1,153 s | 0/8 |
| MOV, 2 Mbit/s | 8/8 | 4/8 | 0,879 s | 8/8 |

Contando las dos repeticiones por estímulo, se obtuvieron 16/16 aciertos directos y 4/16 en el MOV. Los errores medios respectivos fueron 0,050 y 0,985 s. Hubo 0/16 y 8/16 falsos cruces. Las repeticiones comparten la misma señal directa. Los denominadores independientes de la construcción factorial son ocho estímulos con cruce y ocho controles.

Los archivos resultaron pequeños por el fondo casi constante. El tamaño del MOV dividido por su duración equivale a 0,278 y 0,318 Mbit/s en promedio con los objetivos de 12 y 2 Mbit/s respectivamente. Sería incorrecto extrapolar que un objetivo de bitrate asegura más señal en un iPhone. En la banda de 6 a 8 s, la diferencia absoluta media de fracción recuperada entre canales fue de 4,16 puntos porcentuales con amplitud 6 y 1,43 con amplitud 18. El umbral y el diseño artificial explican parte de la sensibilidad.

## Un perfil temporal pequeño y su limitación

[Perfil386.swift](Perfil386.swift) almacena en memoria el instante relativo en microsegundos y las diferencias R−G de cada zona respecto a su primera muestra. Se supone que cada zona fue seguida de forma correcta. Se reserva un código para ausencia de seguimiento y nunca se sustituye la zona por una vecina. Este prototipo no conserva imágenes. Incluso las series relativas son sensibles. En el ensayo solo se persistieron señales de los patrones sintéticos. Las pruebas verifican también que la reconstrucción de cada muestra difiera como máximo en medio paso de 1/64 de nivel.

| Frecuencia | Datos en 40 s¹ | Aciertos | Error medio | Falsos cruces |
|---|---:|---:|---:|---:|
| 5 Hz | 6.000 bytes | 8/8 | 0,100 s | 0/8 |
| 10 Hz | 12.000 bytes | 8/8 | 0,050 s | 0/8 |
| 15 Hz | 18.000 bytes | 8/8 | 0,058 s | 0/8 |
| 30 Hz | 36.000 bytes | 8/8 | 0,046 s | 0/8 |

¹ Carga útil de 30 bytes por muestra, sin contar la estructura Swift, la asignación de memoria ni el seguimiento. Se conserva la primera muestra de cada intervalo. Se requieren al menos 7/30 s entre la primera y última muestra del cruce sostenido. Los tiempos programados coinciden con las rejillas de 5 y 10 Hz. No se concluye que esas frecuencias sean óptimas.

Se añadió al perfil compacto de 10 Hz una deriva R−G idéntica en las 13 zonas. Comienza en la retirada, crece linealmente hasta el segundo 8 y después permanece estable. Esta prueba posterior se aplica al perfil numérico. No representa una medición del ruido de un teléfono.

| Deriva a 8 s, niveles R−G | Aciertos | Falsos cruces |
|---|---:|---:|
| −0,25 | 1/8 | 0/8 |
| −0,10 | 4/8 | 0/8 |
| 0 | 8/8 | 0/8 |
| +0,10 | 7/8 | 8/8 |
| +0,25 | 3/8 | 8/8 |

El margen entre el 89,5 % y el 90 % equivale a solo 0,03 o 0,09 niveles para estas amplitudes. Una deriva coherente entre regiones puede superar ambos. La mediana espacial no rechaza un sesgo compartido. Una prueba en el teléfono debería acompañar la serie directa con referencias externas, visibilidad y estabilidad de la cámara, manteniendo la abstención cuando el sesgo residual pueda explicar el supuesto cruce.

## Control adicional con un testigo externo sintético

En otra prueba exploratoria se fijó la deriva del parche en +0,10 al segundo 8. Se generó aparte un testigo numérico sin señal de tejido, con la misma forma de rampa y distinta amplitud. Este testigo representa un cambio de luz estimado fuera del parche. No procede de una región de cámara real. El lector resta el testigo de la serie de 10 Hz y ensaya los extremos de un error residual supuesto de ±0,10 niveles desde la retirada. No recibe el objetivo ni sabe si la curva se detendrá.

Una cifra requiere que ambos extremos crucen de forma sostenida antes de 8 s, a menos de un segundo de distancia entre sí. Se informa el punto medio. Si ambos superan el umbral a partir de 8 s solo cabe la categoría prolongada. Ante discrepancia de lado, cruce ausente o separación temporal excesiva, se omite la cifra. El intervalo es de sensibilidad a la deriva bajo una cota supuesta. No tiene cobertura estadística garantizada. El ancho inferior a un segundo limita la distancia al punto medio dentro de ese intervalo y no controla otras fuentes de error.

| Deriva del testigo | Deriva residual | Aciertos solo restando el testigo | Falsos cruces solo restando | Aciertos entre cifras emitidas con la cota | Falsos cruces con la cota |
|---|---:|---:|---:|---:|---:|
| 0,00 | +0,10 | 7/8 | 8/8 | 5/5 | 0/8 |
| +0,10 | 0,00 | 8/8 | 0/8 | 5/5 | 0/8 |
| +0,20 | −0,10 | 4/8 | 0/8 | 2/2 | 0/8 |
| −0,10 | +0,20 | 4/8 | 8/8 | 4/6 | 4/8 |

La última fila es una prueba deliberada fuera del supuesto. En las tres primeras la cobertura sobre las ocho recuperaciones fue 5/8, 5/8 y 2/8. El testigo opuesto dejó un error doble del permitido. La abstención por intervalo perdió su protección en cuatro de ocho detenciones. Antes de usar este enfoque en un teléfono habría que estimar la discrepancia entre varios testigos reales y el parche. La prueba no justifica fijar una tolerancia universal de 0,10 ni introducir esta regla en la app.

## Diagnóstico local de una exportación del iPhone

El comparador admite el archivo voluntario **Calibracion-Capilar-340.json** descrito en [Directa 334](../../iPhone/Directa334.md). Se requiere una marca externa de retirada en segundos desde el inicio del video. El resumen 334 carece de esta serie. El ejemplo usa 2,0 s únicamente como ilustración. No se escribe un informe privado en el proyecto.

```bash
python3 -B camara386.py --calibracion340 "$CALIBRACION" --retirada 2.0
```

Se examinan solo bloques cuyas ventanas completas de 250 ±25 ms caben entre los segundos 6 y 8 desde esa marca en el reloj de cámara. Cada grupo de zona y bloque pesa una vez. Se informa de cobertura, disponibilidad del centro, interrupciones y error absoluto del cambio medio R−G. Se distingue una magnitud de origen de al menos 0,1 niveles y otra de 0,01 a menos de 0,1. Los contadores separan casos casi borrados (magnitud restante de como máximo 10 %) y casos con signo invertido. Ambos pueden coincidir. Los bloques ausentes no se rellenan. En la exportación 340 las ventanas se solapan y no se dispone de niveles absolutos, por lo que no se suman cambios para inventar un T90. La salida siempre mantiene ese campo vacío.

## Reproducir

En el repositorio completo, desde Research/Ciclos384, con Xcode, Swift, macOS arm64 y Python con NumPy.

```bash
bash camara386.sh
python3 -B camara386.py
python3 -B pruebas386.py
```

El primer paso regenera los estímulos, aplica el escritor nativo y ensaya el perfil compacto. El segundo recalcula Camara386.json. Los resultados del codificador pueden variar con el sistema. El tercer paso también funciona en el paquete independiente con los agregados incluidos. Los MOV temporales se eliminan al terminar. Las matrices y perfiles sintéticos intermedios permanecen en build/ciclos384/camara386.
