# Capilar 256 · Señales regionales antes de comprimir

**Pregunta del ensayo.** ¿Conserva H.264 el cambio de verde que ya estaba presente en el cuadro de la cámara? El modo opcional de investigación compara siete regiones del mismo cuadro por dos vías. El análisis habitual de Capilar y su criterio de T90 siguen iguales. Esta prueba no produce tiempos de relleno, decisiones sobre pacientes ni estimaciones de falsos positivos clínicos.

## Uso en el laboratorio

1. En **Prueba de cámara · Laboratorio** elige **Señales 256**. Con autorización, coloca el teléfono en vertical y estable. Evita identificadores. Sitúa el pulpejo descubierto bajo los cinco cuadrados blancos y la falange bajo los dos amarillos. Si un cuadro queda fuera del dedo, vuelve a encuadrar.
2. Pulsa **Fijar luz y medir señales**. Espera a «Grabando». Mantén el encuadre, registra el reposo, la maniobra y la recuperación de interés. El límite técnico es 40 s para la toma completa. Los tiempos empiezan en el primer cuadro, no en la retirada.
3. Detén la captura. Revisa los dos testigos por separado. El informe muestra interrupciones, bloqueo, recorte de rojo, contraste perdido y el intervalo con mayor pérdida. Las ventanas incluyen la oclusión y el posible movimiento. Una mano que se desplaza puede cambiar el tejido observado.
4. Cierra para descartar las señales o usa **Guardar señales en JSON…**. Para mantenerlas en el dispositivo elige **En mi iPhone**. La aplicación no escribe una película en este modo. Los datos numéricos también pueden ser sensibles. Otros destinos de Archivos pueden sincronizarse.

## Diseño

La cámara entrega BGRA de 8 bits, vertical, a 1080 × 1920 y 30 cuadros/s. La señal directa ya ha pasado por el procesamiento del teléfono. La segunda vía comprime ese mismo búfer con VideoToolbox H.264 en tiempo real, objetivo de 12 Mb/s y sin reordenación, y vuelve a BGRA en memoria. La diferencia incorpora conversiones de color además de la codificación. El codificador puede comportarse de forma distinta al de la grabación normal. La prueba no recupera datos de videos previos.

Cada zona ocupa 39 × 39 píxeles. El centro coincide con el del encuadre. Los otros cuatro cuadrados se desplazan ±5,6 % del ancho en ambos ejes. Los dos testigos se sitúan hacia la base del dedo a 20 % y 36 % del ancho. Estas posiciones son fijas. La cámara no confirma qué objeto ocupa cada zona, ni que ambos testigos sean independientes de la señal central.

El JSON guarda las listas `direct` y `decoded`, tiempos relativos en microsegundos, medias RGB, recuentos de rojo y verde ≥254 y verde ≤1, geometría y resumen. La vía directa incluye exposición, ISO, ganancias de blancos, posición del objetivo y bloqueo, leídos del dispositivo al recibir cada cuadro. Su sincronía con el sensor queda por verificar. El informe cuenta un aviso de rojo si alguna zona central directa contiene al menos 10 % de píxeles rojos ≥254.

La sesión admite hasta 1.200 pares. Se rechaza la prueba si falta una contraparte, los tiempos dejan de crecer, el desfase supera 4 ms, cambia el formato, falla el códec o se llena la cola de 20 muestras comprimidas. El informe distingue descartes de la cámara y saltos de más de 50 ms. Los saltos y las zonas con al menos 5 % de píxeles verdes recortados hacia un extremo interrumpen las ventanas. La cámara puede omitir cuadros antes de ambas vías.

Para cada testigo se calcula `C = 2,2 × ln(mediana de los cinco verdes centrales / verde del testigo)`. El factor 2,2 es una escala fija aproximada. El error medio absoluto del informe compara C en los pares válidos. El cambio temporal usa el cuadro más cercano a 250 ms antes, con tolerancia ±25 ms. Es evaluable si el módulo del cambio directo alcanza 0,010. Hay pérdida si el cambio decodificado, proyectado al signo del directo, conserva como máximo el 75 % de su magnitud. Una inversión cuenta también como pérdida. Las ventanas se solapan. Estos umbrales son instrumentales.

## Banco sintético en macOS

Se verificaron **1.254 parejas** de cuadros 1080 × 1920 con marcas de tiempo ligeramente irregulares, desfase máximo 0 µs y cero saltos en esta ejecución. El ensayo plano carece de textura. Los demás comparten una textura cambiante de 32 niveles. Los estímulos rápidos cambian en triángulo, con un tercio entero del cambio en el testigo cercano. Cada uno dura 90 cuadros.

| Estímulo | Tasa objetivo | Ventanas evaluables, testigo lejano | Pérdidas | Inversiones incluidas | Pérdidas, testigo cercano |
|---|---:|---:|---:|---:|---:|
| Plano | 12 Mb/s | 0 | — | — | — |
| 2 niveles | 12 Mb/s | 43 | 18 | 1 | 22 de 43 |
| 12 niveles | 12 Mb/s | 69 | 7 | 1 | 13 de 69 |
| Los mismos 12 niveles | 2 Mb/s | 69 | 28 | 7 | 33 de 69 |

La comparación lenta usa tres secuencias de 298 cuadros a 12 Mb/s. El centro recibe cuatro niveles de verde multiplicados por `exp(−ln(10) × t / 7,64)` con tramado reproducible para las fracciones. Una segunda secuencia conserva al menos 0,1058 de residuo, equivalente a detener el cambio en 89,42 %. La tercera repite el primer estímulo. El tiempo de 7,64 s forma parte del generador. No se estima a partir de imágenes.

En los tres casos hubo **cero ventanas evaluables** con la regla rápida. Por eso comparamos también la diferencia de contraste entre el estímulo detenido y el que continúa, cuadro a cuadro, con testigo lejano y ruido compartido. El prefijo hasta 7 s fue idéntico y la repetición dio diferencia nula en esta ejecución.

| Tramo del generador | Signo positivo directo | Signo positivo tras H.264 | Diferencia media directa | Diferencia media tras H.264 |
|---|---:|---:|---:|---:|
| 7,64 a <8 s | 10/10 | 8/10 | 0,000722 | 0,000598 |
| 8 a <9 s | 30/30 | 27/30 | 0,001813 | 0,002467 |
| 9 a <10 s | 28/28 | 20/28 | 0,003078 | 0,001834 |

Con la señal directa, 68 de 68 diferencias conservaron el signo esperado. Con H.264 fueron 55 de 68. Cada comparación requiere los dos estímulos conocidos y sincronizados. Los cuadros están correlacionados y una toma real carece de ese doble. El resultado motiva conservar las trazas previas a la compresión. No permite calcular la cobertura de Capilar.

La herramienta local `contraste256.py` añade un análisis exploratorio. Compara dos promedios de 250 ms separados un segundo con seis o más pares por bloque, sin atravesar recortes ni huecos. En las 35 ventanas de la secuencia que continúa, el cambio absoluto directo medio fue 0,00628 y el error absoluto medio de ese cambio fue 0,00350. Un informe sin ventanas rápidas evaluables deja la pérdida indeterminada.

## Reproducir

Solo con Python 3 y los archivos de esta carpeta se pueden revisar las cifras sin cámara y sin medios audiovisuales.

```sh
python3 auditar256.py
python3 contraste256.py
```

`Ensayos.json.gz` contiene únicamente trazas sintéticas. El auditor verifica identificadores SHA-256 de los estímulos, geometría, sincronía, recortes, estadísticas de ambas referencias, separación entre estímulos y el resumen `Resultados.json`. Para revisar un JSON local del modo de investigación, ejecuta `python3 contraste256.py /ruta/al/archivo.json`. Imprime estadísticas en la terminal sin crear archivos. No incorpores capturas personales al banco.

Con el repositorio completo, desde su raíz, ejecuta `bash Research/Ciclos252/captura/probar.sh` en un Mac con Xcode. Compila `iPhone/App/RegionalCapture.swift` y `iPhone/Tests/RegionalCaptureTest.swift`, ejercita entradas inválidas, interrupciones, saturación, inversión, alineación temporal, cancelación y los siete estímulos. Guarda la nueva ejecución en `build/ciclos252/captura/rerun` sin cambiar el banco. El resultado decodificado puede variar según el equipo. Luego compila el proyecto para iPhone sin firmar ni instalar.

Dos ejecuciones en este Mac produjeron trazas idénticas. Se comprobó la compilación Release arm64 sin firma con Xcode 27.3. Falta verificar en un iPhone físico la alineación de las guías, los bloqueos, la carga sostenida, el comportamiento al interrumpir, la exportación y el efecto de la cámara real. No se probaron videos personales ni se hizo validación clínica.
