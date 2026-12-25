# Capilar 594B · Cuándo conservar una toma con zonas sin referencia

Experimento secundario diseñado tras revisar los rechazos técnicos del [banco Swift 594](Cuadros594.md). Se preservan los datos y resultados de la lectura original. La selección de zonas usa únicamente las referencias del primer segundo de cámara, previo a la compresión. Este ensayo es exploratorio porque la motivación procede del mismo banco.

## Reglas del puente

* Se conservan las 13 zonas centrales cuando todas tienen referencia. [El lector original](nativo594.py) sigue procesando estas capturas.
* Con una a tres referencias centrales ausentes o inestables, [el lector 594B](nativo594b.py) exige el centro anatómico de la cuadrícula, los ocho testigos periféricos y dos o más zonas en cada semiplano a izquierda, derecha, arriba y abajo. Un parche situado en el eje queda fuera del recuento de ese eje.
* El soporte queda fijo durante toda la toma. Cada zona ausente conserva su posición, con valores `NaN` en los tres canales y en la textura. El puente conserva sin modificación las medidas originales del resto.
* Para una lectura parcial exige continuidad de todos los parches aceptados durante el reposo y desde la retirada, incluso entre muestras de la rejilla de 10 Hz. Rechaza cambios de configuración o de fuente continua, huecos, pérdida de seguimiento o incoherencia entre canales y referencias.
* La integración del giro se corta a 8 y a 10 s por separado. Una pérdida en la ventana auxiliar conserva el prefijo. El lector recibe únicamente un documento de señal y el instante externo de retirada. El identificador, perfil, tipo y verdad quedan fuera del cálculo del soporte.

## Resultado de integridad

El puente conserva sin cambios los tensores de las 338 tomas completas. Recupera el acceso a las señales parciales de 11 tomas con 12 zonas centrales y 11 con 10. En las 360 están disponibles los ocho testigos. Estas cifras describen la **disponibilidad de la señal**. La emisión y el acierto de cada T90 requieren una evaluación aparte.

Hay una limitación importante. Ambos perfiles recuperados tienen desfase espacial programado `lag = 0`. En estas escenas la fracción de recuperación media de las zonas que permanecen visibles coincide con la de las trece. Faltan pruebas de pérdida de zonas cuando existe un desfase espacial y la región ausente se recupera a otra velocidad. El número de perfiles recuperados es dos, aunque cada uno aporte once condiciones experimentales.

Con el entorno y banco de [594](Cuadros594.md) ya preparados, ejecutar

```sh
python3 -B nativo594b.py
python3 -B pruebas594b.py
```

Pasaron nueve pruebas sobre soporte espacial, documentos inválidos, conservación de las observaciones, recuento de casos, pérdidas tardías, valores sin referencia, interrupciones y configuración de la cámara. La lectura no carga pesos ni predicciones.
