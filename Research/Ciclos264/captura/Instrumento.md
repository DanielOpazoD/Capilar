# Protocolo de banco óptico · 268

El objetivo es estimar cuánto cambia una señal por la captura, la codificación y el desfase entre dos relojes. No se necesita una mano para comprobar la instalación. No se debe usar una pantalla de consumo como referencia fotométrica calibrada.

## A. Probar solo el reloj

1. Abrir [Baliza268.html](Baliza268.html) en una pantalla externa al teléfono. Evitar cambios automáticos de brillo o tamaño durante el ensayo. La marca lateral se ilumina brevemente siete veces.
2. En la app de iPhone compilada con esta versión, abrir **Prueba de cámara · Laboratorio → Señales 256** y activar **Baliza de referencia · 268**. El cuadrado celeste queda en la misma fila que el central, al 18 % del ancho desde el borde izquierdo. Usar soporte y encuadre vertical. Ajustar la distancia para que los siete cuadrados y la baliza queden dentro de sus parches.
3. Mantener el patrón inmóvil y pulsar **Fijar luz y medir señales**. Al ver «Grabando» en el teléfono, iniciar los pulsos en el navegador. Dejar que terminen. Detener la toma y guardar el JSON de esa misma ejecución antes de reiniciar. El registro tiene una secuencia distinta en cada ejecución.
4. Con los dos archivos disponibles localmente, se puede hacer la comparación en el Mac. La alternativa en la pantalla de resultados del iPhone es **Comparar con referencia externa…** si el archivo de marcas ya está disponible allí. La app lee el JSON que se seleccione. No inicia conexiones con el instrumento. Archivos puede usar un proveedor sincronizado, por lo que conviene trabajar con copias locales.
5. Si el patrón se interrumpe, los cambios de la marca no se distinguen o se altera el encuadre, repetir desde el inicio. Detener y descartar las tomas incorrectas.

El navegador guarda el tiempo de las llamadas de dibujo, con origen relativo. El archivo lleva `schema: capilar-clock-268`, `origin: display`, `calibrated: false` y `frames: []`. Esta vía devuelve exclusivamente el ajuste del reloj. Una pantalla puede introducir latencia variable, barrido y diferencias entre el instante de dibujo y la salida luminosa. La coincidencia de las marcas no verifica la sincronía absoluta del sensor.

## B. Comparar también el verde con un instrumento

Usar una referencia óptica que observe el mismo estímulo de forma independiente de la cámara del teléfono. Una segunda lectura del mismo H.264, su señal previa al códec o los niveles programados de una pantalla no sirven como medición independiente. Documentar en el laboratorio la calibración, incertidumbre, geometría y sincronía del instrumento. Si no existen, utilizar el modo de reloj.

* Preparar siete parches y una baliza lateral con separación óptica del tejido. No iluminar el resto del patrón al cambiar la baliza. Verificarlo primero con los siete parches constantes. Reservar el resto de las pruebas para cambios locales, cambios comunes y traslaciones conocidas.
* Registrar en el **mismo reloj del instrumento** las subidas de la baliza y el verde de los siete parches. Usar un origen relativo, microsegundos enteros crecientes y duración comprendida en 120 s. Registrar primero reposo, después 5 a 32 pulsos irregulares completos y finalmente reposo. Incluir al menos tres cuadros bajos iniciales y finales, tres cuadros altos por pulso, y tres bajos entre pulsos. Se recomienda una duración alta cercana a 170 ms y separaciones irregulares de 0,8 a 1,7 s. No reutilizar la misma secuencia entre ensayos. Mantener el registro de cámara completo dentro de 40 s.
* Usar un patrón distinto por ensayo y conservar la correspondencia documental entre ambos archivos. Las subidas de la baliza se emparejan por orden. Repetir el patrón permitiría emparejar dos ensayos distintos accidentalmente.
* Calibrar las siete señales a **niveles equivalentes de verde de 8 bits** usando una calibración anterior, fijada sin consultar los errores de la toma. Identificar y registrar por separado el espectro, la exposición, el tiempo de integración, la respuesta de cada dispositivo y la homogeneidad dentro de las regiones. La app no deduce esa calibración.
* El orden es centro, superior izquierda, superior derecha, inferior izquierda, inferior derecha, testigo cercano, testigo lejano. Cada zona tiene 39 × 39 píxeles en el cuadro de 1080 × 1920. Las cuatro esquinas están a ±5,6 % del ancho en ambos ejes. Los testigos están en el eje vertical a 20 % y 36 % del ancho por debajo del centro. Registrar los mismos puntos en la referencia.
* Generar el archivo de referencia JSON con 2 a 30.000 muestras, valores en [2, 253] y separación máxima de 8 ms. Debe cubrir al menos desde el primer pulso al último. Se recomienda 250 Hz si el instrumento lo admite. El límite por archivo es 8 MB. El identificador del esquema y el origen son obligatorios.

Este fragmento ilustra la estructura y el orden. Faltan las demás filas necesarias para cubrir el ensayo.

```json
{
  "schema": "capilar-green-268",
  "origin": "instrument",
  "calibrated": true,
  "pulseUS": [750000, 1660000, 3000000, 4120000, 5620000],
  "frames": [
    {"us": 0, "green": [145, 124, 126, 125, 122, 119, 117]},
    {"us": 4000, "green": [145, 124, 126, 125, 122, 119, 117]}
  ]
}
```

Para un generador sintético que expresa niveles digitales conocidos usar `origin: synthetic`. La aplicación exige distinguir ese caso. No puede acreditar la información declarada. No insertar archivos obtenidos de personas en el repositorio ni en el paquete de auditoría.

## Interpretación y criterios de rechazo

* La cámara debe entregar pares con PTS crecientes, sin huecos superiores a 50 ms, descartes ni pérdida de bloqueo de exposición, balance o foco. El desfase directa–decodificada se limita a 4 ms tanto para los cuadros como para las subidas emparejadas. Es un control interno, **no una precisión de 4 ms respecto al instrumento**.
* La baliza se detecta por el punto medio del mínimo y máximo de verde en cada vía, con rango de al menos 60 niveles y valores dentro de [2, 253]. Se usa el centro temporal entre las exposiciones que enmarcan cada subida. Se exigen pulsos de 80 a 400 ms. Los intervalos externos deben ser de 450 ms o más, variar al menos 180 ms entre el más largo y el más corto y abarcar 3 s o más entre primera y última subida.
* Se ajusta la transformación lineal entre relojes únicamente con la primera y última subida. Se admite pendiente entre 0,98 y 1,02. Se comprueban las marcas interiores sin usarlas para ajustar. El mayor residuo permitido es 1,02 veces el mayor intervalo entre cuadros directos. No se desplazan las señales de color para mejorar su concordancia. Un desfase constante invisible para la baliza y el barrido de otras filas siguen siendo posibles.
* Se interpola el verde de la referencia linealmente en los tiempos emparejados. Se usa solo el tramo entre las marcas extremas, recortado por ambos lados para comprobar el reloj adelantado y retrasado. El desplazamiento de sensibilidad es el mayor entre 33.334 µs y el mayor intervalo observado de cámara. Esta perturbación no constituye un intervalo de confianza.
* La comparación de color requiere al menos 20 ventanas de 250 ± 25 ms. El comienzo se elige lo más cercano posible a 250 ms antes, prefiriendo el más antiguo si hay empate. Una zona de cámara con al menos 5 % de píxeles verdes ≤1 o ≥254 interrumpe todas las series de la comparación. Se usan ventanas comunes incluso si se informa solo un contraste. Las marcas de tiempo y las ventanas empiezan en la cámara. No se infiere el inicio de una maniobra.
* El error entre cámara y referencia incluye calibración, diferencias espectrales, exposición, encuadre y reloj. El error del códec incluye las conversiones de color. La comparación de testigos ayuda a investigar cambios comunes sin asegurar independencia biológica. Para medir el efecto del seguimiento habría que conocer la posición del mismo tejido por separado. La cámara guarda únicamente estadísticas de zonas fijas y no puede verificar después la identidad anatómica.
