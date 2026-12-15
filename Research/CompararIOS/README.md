# Comparar el mismo video en Mac e iPhone

El [comparador local](Comparar.html) permite revisar las dos exportaciones de Pulpejo 2.1.16 sin compartir videos ni identificadores. Descarga el HTML, ábrelo en un navegador y elige los CSV. La página no incluye librerías externas y bloquea conexiones de red. El botón de borrado vacía las dos lecturas en memoria y conserva los archivos originales.

- Emplea exactamente la misma toma original en ambos equipos. Si es una prueba de cámara, conserva el original grabando con la app Cámara del teléfono. La cámara interna de este prototipo solo guarda una copia temporal.
- Si se emite solo un intervalo, el comparador conserva esa presentación. Para revisar el cálculo muestra la diferencia absoluta entre los cruces internos. No infiere un T90 a partir del punto medio.
- Si se rechaza una toma, guarda el motivo en el cuaderno de prueba y contabiliza el rechazo. La ausencia de CSV no debe eliminar el intento del denominador.
- El comparador comprueba los tiempos de los cuadros y el indicador de simulación cuando existe. No verifica la identidad del video. Para evitar confusiones no mezcles archivos procedentes de varias tomas.
- El criterio técnico usa una diferencia inferior a 5 ms en retirada y cruce interno, con presentación, cruce a centésimas e intervalo iguales. Establece reproducibilidad, sin acreditar exactitud clínica.

## Comprobación de formato en el Mac local

Se generaron seis variantes del ejemplo sintético de 527 cuadros de la app. Se reescalaron a 1080 × 1920, 30 fps, SDR BT.709, H.264 High o HEVC Main, CRF 16. La copia horizontal se rotó al codificar, y se creó otra versión de la misma pista con una rotación de presentación de 90 grados sin volver a codificar.

| Formato | Vertical | Horizontal | Giro por metadatos |
|---|---:|---:|---:|
| H.264 | 1,417 s | 1,422 s | 1,422 s |
| HEVC | 1,432 s | 1,416 s | 1,416 s |

La retirada coincidió en 2,567 s del video. La escena original daba 1,383 s en este Mac. Todas las versiones permitieron una cifra con aviso local. El cambio de orientación por metadatos conservó el cruce de la pista horizontal. La recodificación y el cambio de escala sí afectaron a los tiempos. Es una sola escena con copias dependientes. Las tres entradas negativas de formato fueron un archivo ilegible, uno de un segundo y uno de 41 segundos. Las tres quedaron sin lectura. Esto no mide la sensibilidad ni la tasa de falsos positivos en maniobras reales.

Consulta también los [controles de decodificación](../../iPhone/Tests/RGB.md) y la [guía de iPhone](../../iPhone/README.md).

Consulta las [pruebas de la presentación móvil y del filtro de reflejos](Pruebas.md), con el desglose de 800 videos simulados.
