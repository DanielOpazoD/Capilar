# Capilar 450 · Del búfer de cámara a la señal temporal

La captura directa ya medía 13 zonas antes de comprimir. El resumen 334 conserva promedios y la calibración 340 agrupa cambios en bloques de 250 ms. La tercera opción permite observar el mismo tejido seguido por el algoritmo en ambas fuentes, cuadro a cuadro, para investigar cuándo se pierde un cambio débil. El seguimiento de textura puede equivocarse de tejido.

El [flujo de captura](../../iPhone/Directa334.md#serie-por-cuadro-450) conserva **Resumen 334** como opción inicial. **Serie 450 · cada cuadro** requiere selección y confirmación explícitas. Su contenido es sensible. Para conservarlo en el teléfono, usa **En mi iPhone**. La serie se prepara al terminar la comprobación del MOV y se omite del resumen 334 y de la calibración 340. El motor de lectura de la app y sus bloqueos conservan su comportamiento.

## Contrato de la serie

La raíz usa `schema = capilar-signal-450`. Los tiempos son microsegundos relativos a la toma. La primera muestra utilizable de cada zona puede ser posterior al inicio. No hay marca automática de retirada, color de reposo certificado ni medición de T90.

| Campo | Contenido |
| --- | --- |
| `pairs`, `frames` | Entre 2 y 1200 pares de cuadros en orden estricto. Solo cuadros admitidos por el codificador y correctamente sincronizados. |
| `dropped`, `skipped` | Descartes de cámara y omisiones de escritura. Estos cuadros quedan fuera de la serie. |
| `maximumOffsetUS`, `gaps` | Mayor desfase absoluto aceptado y cantidad de saltos. Si alguna pareja supera 4000 µs o faltan parejas, se rechaza la comparación. |
| `originUSByZone` | Marca de cámara del primer color directo utilizable en cada zona, o `null` si falta. Sin zona útil se inhabilita la exportación 450. |
| `cameraUS`, `movieUS`, `gap` | Marcas de cada par y salto mayor de 50 ms en alguna fuente desde el par anterior. |
| `issues` | Lista de incidencias de cámara o de registro común. Puede reunir `unconfirmed`, `exposure`, `balance`, `focus` y `lost`. |
| `zones` | Trece entradas por cuadro ordenadas en filas de 1, 3, 5, 3 y 1 zonas. La séptima es la central. |

Con `status = paired`, cada terna RGB de `camera` y `movie` expresa la diferencia entre la suma actual del canal y la suma de referencia **de cámara** de esa zona. Dividir por `pixelsPerZone = 729` recupera la diferencia media en niveles de 8 bits. Conservar las sumas mantiene la resolución de un nivel en un píxel. Se puede reconstruir el error absoluto por canal del MOV respecto de la cámara. Faltan los valores absolutos necesarios para recalcular (R−G)/(R+G).

Con `movieClipped` solo se conserva `camera`. Los estados `cameraClipped`, `bothClipped`, `weakTexture`, `ambiguous`, `mismatch`, `edge`, `unstable` y `lost` omiten ambos colores. Una inestabilidad de cámara tiene prioridad sobre la pérdida de registro y ambas pueden aparecer en `issues`. El [analizador local](serie450.py) corta cada comparación en los huecos, sin interpolación.

## Reproducir en un Mac con Apple Silicon

Los dos MOV se generan y se eliminan localmente. Ambos pasan por el codificador y el decodificador reales del Mac, con entrada sintética BGRA a 1080 × 1920, 30 cuadros por segundo. Los destinos de los JSON deben ser nuevos.

```bash
dir="$(mktemp -d)"
CAPILAR_450_SINTETICO="$dir/Serie.json" CAPILAR_450_LENTO="$dir/Lentos.json" \
  bash iPhone/directa328.sh --completa --deformar --barrido --lentos
python3 Research/Ciclos450/serie450.py "$dir/Serie.json"
python3 Research/Ciclos450/serie450.py "$dir/Lentos.json" --retirada-us 0
```

El ensayo de deformación obtuvo 1200 pares, 0 µs de desfase máximo y una pérdida común programada. La zona 9 perdió otras 126 muestras por oclusión y la zona 13 permaneció ambigua. Los recuentos de pares utilizables por zona coincidieron con el resumen 334. Se comprobaron aparte el recorte asimétrico, los saltos, la conservación de una diferencia de un nivel en un solo píxel, el rechazo de desfases excesivos y la separación de los tres formatos.

El segundo ensayo encadena cuatro rampas de diez segundos. Dentro de cada rampa el canal verde desciende 8 × (1 − 10^(−t/T90)) niveles sobre una textura fija. La cuarta usa T90 nominal de 7,5 s y se detiene al 89 %. El punto de partida, la amplitud y el centro son conocidos. Se registra el comienzo de la primera secuencia de seis cuadros por encima o al nivel del 90 % de esa amplitud, respecto del inicio de cada rampa en cada fuente. La regla es solo una sonda del códec.

| Rampa | Búfer directo | MOV decodificado |
| --- | ---: | ---: |
| 6,0 s | 6,0 s | 5,0 s |
| 7,5 s | 7,5 s | 9,3 s |
| 8,5 s | 8,5 s | Sin cruce |
| Detención al 89 % | Sin cruce | Sin cruce |

Son cuatro ejemplos instrumentales de una ejecución en Mac. Las conversiones de color y la codificación pueden variar entre dispositivos. Hay una sola textura, un canal con cambio, una amplitud conocida y un control. El experimento aísla la distorsión de la ruta de guardado. No demuestra precisión clínica, rendimiento del modelo, ausencia de falsos positivos en una población ni superioridad en iPhone. La prueba en teléfono físico sigue pendiente.

## Análisis local de una exportación

Desde este directorio, ejecutar con Python 3.11 o superior, sin conexión a la nube.

```sh
python3 serie450.py /ruta/Serie-Capilar-450.json > comparacion.json
python3 serie450.py /ruta/Serie-Capilar-450.json --retirada-us 4200000 > diez-segundos.json
python3 pruebas450.py
```

4 200 000 µs es una marca de ejemplo que debe sustituirse por el inicio observado de retirada. El segundo comando restringe la comparación a los diez segundos siguientes como máximo. El primero usa toda la toma, incluida la compresión. Se compara el cambio de R−G en ventanas continuas de 250 o 1000 ms, con tolerancia de 25 ms. Se excluyen huecos y zonas no emparejadas. Para cambios directos de al menos 0,5 niveles se cuentan inversiones de signo y atenuaciones hasta el 10 % o menos de la magnitud inicial. Ambas pueden coincidir. La ganancia se estima por mínimos cuadrados sin intercepto. Ventanas y zonas cercanas están correlacionadas. El recuento no equivale al número de muestras independientes.
