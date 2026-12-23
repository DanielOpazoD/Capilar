# Diagnóstico local de una grabación real

El archivo permitió muestrear 109 cuadros de 1080 × 1920. La última marca temporal fue 3,602 s. El lector obtuvo «sin retirada» en las cuatro escalas. Incluso si se localizara la retirada al inicio, faltaría tiempo para cubrir los 9,90 s posteriores que exige esta versión de investigación.

## Dónde se interrumpe la detección

El detector interpreta el primer cambio sostenido a 1,902 s como entrada del operador. Usa los cuadros entre 0,50 y 0,97 s después de esa entrada para representar el contacto. Solo busca la salida más de 1,02 s después de la entrada. Quedan siete muestras a aproximadamente 10 Hz. Exige separación sostenida frente a la imagen de contacto y movimiento simultáneo entre muestras.

| Escala | Separación máxima / umbral | Movimiento máximo / umbral |
|---|---:|---:|
| 48 × 80, lector actual | 11,00 / 18,85 | 4,45 / 4,97 |
| 45 × 80, proporción original | 10,84 / 18,39 | 4,46 / 4,97 |
| 96 × 160 | 12,51 / 22,61 | 5,71 / 5,01 |
| 192 × 320 | 13,10 / 24,04 | 6,61 / 5,03 |

Las cifras son magnitudes internas de cambio espacial, con máximos calculados por separado. Una mayor resolución permite detectar movimientos breves. También aumenta la variación durante el contacto estimado y, con ella, el umbral de separación. Ninguna escala lo supera. Esto ocurre antes del filtro de resolución del lector de color.

Como control adicional se proyectó cada imagen tardía sobre el cambio espacial que llevaría desde el contacto estimado (0) a la imagen inicial (1), descontando la media por canal. A 48 × 80 el máximo fue 0,017. Este cálculo describe el encuadre completo y puede ocultar movimiento localizado. No cuantifica perfusión. Sin anotación independiente se desconoce si el primer cambio fue realmente la entrada, una retirada u otro movimiento. Tampoco se puede atribuir el rechazo únicamente a la resolución.

La siguiente prueba debería anotar por separado entrada, retirada y visibilidad del pulpejo en secuencias completas, junto con recortes que empiezan durante la presión. La aplicación podría distinguir una grabación insuficiente de una retirada incierta antes de calcular el color. No se modificó el motor ni se estimó un tiempo de relleno.

## Reproducción

Desde esta carpeta, con el repositorio completo y la variable de entorno `MOV` apuntando a un archivo local autorizado, ejecutar lo siguiente.

```bash
source ./entorno.sh
OPENCV_LOG_LEVEL=SILENT "$P" -B diagnostico_mov.py --video "$MOV"
```

La prueba emplea un hilo de OpenCV y un hilo de decodificación, procesa las imágenes en memoria y devuelve solo agregados. La grabación queda fuera del paquete.
