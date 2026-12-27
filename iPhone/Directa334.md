# Directa 450 · Seguimiento del color en 13 zonas del pulpejo

La pregunta de este laboratorio es cuánto cambia la señal de color del mismo lugar al guardar una toma de iPhone. El teléfono compara el búfer BGRA de la cámara con el MOV H.264 que acaba de escribir. La entrada ya pasó por el procesado de cámara. La diferencia observada incluye las conversiones de color y la lectura del archivo.

El ensayo está separado del motor habitual. No detecta la retirada, no estima el T90 y no atribuye los cambios de color a una causa fisiológica.

## Grabar una toma

1. Con autorización, abre **Prueba de cámara · Laboratorio** y selecciona **Directa 450** en el menú. El modo inicial [Directa 564](Directa564.md) permite capturar sin crear un MOV. Evita caras e identificadores. Para una primera prueba técnica puedes usar un objeto mate con textura.
2. Mantén el iPhone vertical e inmóvil, con luz difusa. Comprueba que la yema descubierta ocupa los 13 puntos celestes. Revisa foco, brillo y avisos de cámara.
3. Pulsa **Comparar captura directa**. Al aparecer **Grabando**, conserva el pulpejo descubierto durante 1 a 2 segundos. El primer cuadro aporta las referencias de textura. Una zona sin detalle al inicio puede quedar inutilizable durante toda la toma.
4. Aplica la presión de tu protocolo y retira el dedo evitando arrastrar la yema. Continúa al menos 10 segundos, o 15 si a los 5 el color continúa cambiando. El máximo total son 40 segundos.
5. Detén la grabación. Revisa **Calidad de la comparación**, los pares útiles de la zona central y **Detalles de las 13 zonas**. El dedo que comprime puede interrumpir el seguimiento. La zona 7 es el centro. Las demás se numeran por filas de arriba abajo y de izquierda a derecha, en grupos de 1, 3, 5, 3 y 1.
6. Si hay autorización, deja **Resumen 334** seleccionado, pulsa **Guardar archivo…** y elige **En mi iPhone** para mantener el archivo local. Solo se exportan agregados, sin imágenes, series por cuadro, posiciones individuales, fecha ni identificadores. Trátalos como información sensible. La app libera el MOV temporal al completar la comparación y limpia posibles restos de interrupciones al siguiente arranque.

## Serie por cuadro 450

Para estudiar cambios lentos sin agrupar los cuadros, selecciona **Serie 450 · cada cuadro** y pulsa **Guardar archivo…**. Se ofrece cuando hay al menos una muestra directa utilizable. Confirma la exportación y elige **En mi iPhone**. El archivo `Serie-Capilar-450.json` contiene una señal temporal sensible. Otros destinos pueden sincronizarla. La app no envía la serie ni la conserva como historial. Cierra el informe después de guardar los archivos necesarios.

Se conservan las diferencias de color de las 13 zonas respecto del primer cuadro de cámara utilizable de cada una. Ese origen puede ser posterior al inicio y diferir del reposo. Una zona válida en cámara sigue disponible cuando el MOV se satura. El archivo omite fotografías, video, colores absolutos, fecha, posiciones individuales e identificadores. No contiene la hora de retirada ni un T90. Una ausencia de señal carece de valor numérico.

El [analizador local](../Research/Ciclos450/serie450.py) comprueba la sincronía y calcula la pérdida por zona sin unir fragmentos interrumpidos. Desde la raíz del repositorio ejecuta `python3 Research/Ciclos450/serie450.py /ruta/privada/Serie-Capilar-450.json`. Si se conoce la retirada, la opción `--retirada-us` limita el análisis a los diez segundos siguientes a esa marca relativa en microsegundos. El [contrato y las pruebas](../Research/Ciclos450/Captura450.md) describen cómo reproducir el ensayo.

## Calibración temporal 340

Al terminar la comparación se conserva **Resumen 334** como opción inicial. Si hay suficientes pares válidos, puedes elegir **Calibración 340 · 250 ms** y pulsar **Guardar archivo…**. Se requiere una confirmación para guardar el nuevo archivo. Contiene una serie temporal sensible. Usa únicamente tomas autorizadas y un destino privado. El resumen 334 sigue excluyendo esta serie. Si necesitas ambos archivos, guárdalos por separado antes de cerrar el informe.

En el formato `capilar-calibration-340` cada fila de `bins` tiene un bloque de 250 ms desde el inicio del video, una zona de 1 a 13 y un recuento de ventanas. El bloque se asigna por el extremo final de cada ventana. Las ventanas duran 250 ±25 ms en ambas fuentes, se solapan y se exigen al menos tres en cada grupo. Se usan las mismas exclusiones por movimiento, saturación, pérdida de seguimiento, discontinuidad y cámara inestable que en el resumen habitual. Una fila ausente significa datos insuficientes.

Los vectores en orden RGB expresan cambios medios con signo en cámara y MOV (`cameraDelta`, `movieDelta`) y el promedio de las diferencias absolutas entre ambos cambios (`meanAbsoluteLoss`). Las unidades son niveles de color. El cálculo se realiza antes de redondear a tres decimales. No hay color absoluto, fotogramas, identificadores, tiempos de reloj ni fecha. La serie mezcla maniobra, luz, movimiento y tejido. No fija la retirada ni la meseta.

El informe local de Capilar 340 permite abrir esta exportación. Con NumPy también se puede ejecutar `python3 Research/Ciclos336/ventanas340.py /ruta/privada/Calibracion-Capilar-340.json` desde la raíz. La pendiente descriptiva de cada canal compara los cambios del MOV con los de cámara, por mínimos cuadrados sin intercepto, ponderando por cantidad de ventanas. Un canal constante no define una pendiente. La lectura de estos datos no sobrescribe la calibración congelada del ensayo.

## Qué se sigue

El registro común de [Directa 328](Directa328.md) orienta la búsqueda. Cada zona compara su propia textura verde del primer cuadro con una vecindad de la posición esperada. Se usa una plantilla de 9 × 9 muestras promediadas sobre celdas de 2 × 2 píxeles, separadas por 4 píxeles. Se prueban desplazamientos de hasta ±12 píxeles por eje en pasos de 2. Se exige lo siguiente.

- Desviación estándar de al menos dos niveles y correlación normalizada de al menos 0,70.
- Si hay otra posición a 6 píxeles o más con correlación a menos de 0,07 del máximo, la zona se considera ambigua. También se descartan los máximos en el límite de búsqueda.
- Deben aportar información al menos tres cuadrantes de la plantilla. En cada cuadrante con suficiente textura de referencia se exige contraste y correlación de al menos 0,45. Esto reduce el riesgo de aceptar una coincidencia parcial durante una oclusión.

El desplazamiento común y las 13 correcciones locales se calculan solo en la imagen directa y se reutilizan en el MOV. Cada lectura usa la media de una zona de 27 × 27 píxeles. Una zona rechazada no se sustituye por otra cercana. Su interrupción invalida las ventanas que la atraviesan sin perder las demás zonas fiables. Si se pierde el registro común o cambian los ajustes de cámara se interrumpen todas. Se mantienen los límites de sincronía, exposición, balance, enfoque y recorte de 328.

Una corrección local grande puede representar deformación del tejido, desenfoque o una coincidencia equivocada. El método aproxima desplazamientos planos por zonas. No garantiza identidad anatómica ni estima profundidad, presión aplicada o movimiento en 3D.

## Leer los resultados

El JSON conserva el esquema `capilar-direct-328` y añade `trackingVersion` igual a 334. Las aplicaciones que solo conocen 328 pueden seguir leyendo los campos anteriores. En 334, los errores y cambios se calculan sobre zonas con seguimiento local confirmado. Para comparar versiones hay que revisar también los denominadores.

| Campo de una zona | Interpretación |
|---|---|
| `valid / pairs` | Cobertura entre todos los pares de cuadros de la toma. El denominador es global. |
| `local.tested` | Cuadros con registro común y cámara estable. |
| `local.tracked` | Cuadros en que se confirmó la textura local antes del control de recorte. Equivale a `valid + clipped`. |
| `local.weakTexture`, `ambiguous`, `mismatch`, `edge` | Rechazos por textura débil, varias coincidencias, falta de coincidencia suficiente o máximo en el borde. Son mutuamente excluyentes y completan, con `tracked`, el total evaluado. |
| `local.corrected` | Cuadros seguidos con desplazamiento adicional distinto de cero. |
| `local.meanResidualPixels`, `maximumResidualPixels` | Media y máximo de la distancia a la ubicación común, en píxeles, entre todos los cuadros localizados. Se omiten si no hubo seguimiento. |

Los bloques `short` (250 ms) y `long` (1 s), globales y por zona, conservan el error absoluto medio del cambio de R−G en niveles. Añaden `meanAbsoluteChromaError` sobre las mismas ventanas. Se calcula C = 100 × (R−G)/(R+G) con los canales medios, y se promedia |ΔC de cámara − ΔC del MOV| en puntos porcentuales. Si ambos canales se multiplican exactamente por el mismo factor, C se conserva. Los reflejos, el procesado no lineal y el balance de blancos pueden modificarlo. Las dos escalas tienen unidades diferentes y las ventanas se superponen.

## Reproducir en un Mac con Apple Silicon

Desde la raíz de Capilar, el primer comando reproduce el control con traslación común. El segundo genera la toma con deformaciones y ejecuta el barrido de posiciones. El destino del JSON debe ser nuevo.

```bash
bash iPhone/directa328.sh --completa
destino="$(mktemp -d)/Directa334.json"
CAPILAR_328_RESUMEN_SINTETICO="$destino" bash iPhone/directa328.sh --completa --deformar --barrido
echo "$destino"
```

Ambos ensayos MOV son sintéticos, de 1080 × 1920 a 30 cuadros por segundo. Se observó un desfase máximo de 0 µs en los 1200 pares de cada toma y una pérdida común prevista por oclusión de un cuadro.

| Ensayo | Pares útiles de zonas sobre 15 600 | Ventanas de 1 s | Error medio absoluto de Δ(R−G) | Error medio absoluto de ΔC |
|---|---:|---:|---:|---:|
| Solo traslación común | 15 587 | 15 080 | 0,627 niveles | 0,212 pp |
| Deformaciones y oclusión local | 14 262 | 13 200 | 0,600 niveles | 0,203 pp |

Las escenas y las ventanas incluidas difieren. La segunda fila no establece una mejora de precisión respecto de la primera. En el control se conservaron las ventanas de 328 y no hubo correcciones locales espurias. En la segunda escena se recuperaron los desplazamientos programados de las zonas 1 y 5 en 567 y 748 cuadros. La zona 9 se rechazó durante 126 cuadros de oclusión local y conservó 1073 pares útiles. La zona 13, deliberadamente repetitiva, quedó sin medición. El centro conservó 1199 pares.

Se repitió la prueba con deformaciones y se obtuvo un JSON idéntico. Las medianas de procesamiento y entrega de cada cuadro en el Mac fueron de 0,76 y 0,65 ms. Los percentiles 95 fueron de 1,46 y 0,81 ms. No incluyen la generación de la escena, la espera al codificador ni la lectura posterior.

### Comprobar la posición independientemente del códec

El barrido opcional desplaza solo la zona superior entre −8 y +8 píxeles en cada eje, con el resto del campo quieto. La textura verde guía el registro. Dos rampas sintéticas en rojo y azul permiten comprobar el error de posición en ambos ejes, usando una segunda imagen de referencia sin codificar. La comparación excluye el cuadro inicial y calcula la media de los errores absolutos de ambos ejes sobre exactamente los mismos desplazamientos admitidos.

| Desplazamiento de la zona superior | Admitidos | Error con traslación común | Error con corrección local |
|---|---:|---:|---:|
| Ambos ejes múltiplos de dos píxeles | 80/80 | 4,500 px | 0,000 px |
| Al menos un eje fuera de la rejilla | 136/208 | 4,118 px | 0,735 px |

Los 72 desplazamientos restantes se rechazaron localmente y no contribuyen al error de ninguna columna. Se usó una sola textura sintética. La sensibilidad a la posición entre pasos de la rejilla sigue siendo una limitación. El rendimiento de captura en vivo y la identidad del tejido con o sin guante requieren pruebas en un teléfono físico. Ningún resultado de estos controles estima precisión clínica o falsos positivos en personas.
