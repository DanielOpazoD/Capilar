# Capilar 432–436 · ¿En qué reloj confiar?

**La revisión 436R consiguió una cifra lenta correcta adicional frente a 430 en 192 recuperaciones lentas del segundo banco. No añadió falsos positivos frente a 430.** La mejora es pequeña y todavía falla al reconocer prolongados. El primer candidato perdió tres aciertos en el examen original. Se conserva 376 como base experimental y se mantiene la aplicación de iPhone sin cambios.

[Abrir el comparador de las dos pruebas](Comparar.html) · [Explorar las curvas del primer banco](Capilar436.html) · [Analizar los fallos originales](Informe436.md)

## Lectura por banco

| Banco y método | Cifras lentas / 192 | Aciertos lentos / 192 | Aciertos entre las cifras | Error medio | Útiles / 384 | FP / 576 |
|---|---:|---:|---:|---:|---:|---:|
| Primero · 430 | 39 | 28 | 71,8 % | 0,419 s | 59 | 2 |
| Primero · 436 | 38 | 25 | 65,8 % | 0,418 s | 57 | 2 |
| Segundo · 376 | 32 | 18 | 56,3 % | 0,481 s | 53 | 20 |
| Segundo · 430 | 39 | 28 | 71,8 % | 0,414 s | 52 | 3 |
| Segundo · 436 | 39 | 29 | 74,4 % | 0,405 s | 53 | 3 |
| **Segundo · 436R** | **40** | **29** | **72,5 %** | **0,402 s** | **53** | **3** |

En el segundo banco, la cobertura lenta pasó del 20,3 % al 20,8 % frente a 430. El nuevo acierto fue una toma de 6,933 s que 436R estimó en 7,348 s. En las 39 cifras lentas compartidas, el error medio bajó 0,0126 s. En 10.000 remuestreos por mano, el intervalo percentil del 95 % de la diferencia de error compartido fue de −0,0212 a −0,0036 s. El intervalo de la ganancia de aciertos fue de 0 a 3. El resultado depende de muy pocas manos. Frente al propio 436, la revisión ganó un acierto y perdió otro. Ambos acabaron con 29.

**La franja de 7 a menos de 8 s sigue abierta.** Frente a 430 hubo 20 frente a 19 aciertos entre 6 y 7 s y el mismo resultado entre 7 y 8 s, 9 de 96. Las dos series de 24 manos no se comportaron igual. Para 436R hubo 22 aciertos lentos de 96 en una y 7 de 96 en la otra. En los 96 casos de 8 a 8,5 s, 436R omitió 87 y clasificó nueve como anteriores a 8 s. También declaró prolongado un caso que ocurrió antes de 8 s. Son los mismos errores de lado que en 430. No hubo declaraciones prematuras en estos lectores.

**Seguridad por archivo.** En el segundo banco se conservaron las tres falsas alarmas de 430. Una de ellas no estaba en 376. También hubo cuatro subestimaciones de lado ausentes en 376. Las tres alarmas de la revisión fueron detenciones simuladas tipo Hill con luz en descenso y sin guante en dos manos. Las dos alarmas del primer banco se dieron con curvas dobles y guante. La variación entre estudios impide atribuir el problema a un único factor. La [regla de promoción](Plan.md) exige conservar la seguridad por archivo frente a todas las referencias, además de recuperar prolongados. No se cumplió.

## Qué limita la cobertura

En el primer examen, 123 de 154 abstenciones lentas tenían al menos uno de siete relojes dentro del margen. Solo se sabe al consultar el resultado simulado. Abrir esas lecturas indiscriminadamente también expondría al lector a controles que parecen recuperaciones. La prioridad es separar una detención tardía de un cruce auténtico antes de elegir el reloj.


## Qué se implementó

1. **432.** Se entrenaron 16 redes para distinguir evidencia de cruce, acierto de cuatro relojes, pérdida de señal y prolongación. La nueva probabilidad de acierto de la mediana de 430 tuvo Brier de 0,067 frente a 0,102 con una tasa constante. El brazo que solo usa resúmenes quedó en 0,065. La arquitectura más compleja no garantizó la mejor predicción.
2. **433.** Se comparó cambio persistente en 13 zonas, continuidad entre vecinos y pico máximo. Se incluyeron el testigo de iluminación externo y la discrepancia con la falange. La extensión invirtió menos pares que el pico y produjo muchos más empates.
3. **434.** Se auditó la señal que sobrevive a la codificación. En el primer banco, 13 pares fueron indistinguibles durante los 15 cuadros desde el cruce. Los trece tenían compresión alta. En cuatro pares no hubo diferencia en todo el archivo.
4. **435.** Se separaron la estimación de tiempo, el cálculo condicionado a una recuperación antes de 8 s y la alerta de prolongación. La revisión pide corroboración mediante un modelo robusto de 36 variables antes de corregir una cifra.
5. **436.** Se contrastaron las decisiones por archivo frente a los lectores históricos. Se repitió la lectura de 171 MP4 del primer banco, incluidas todas las respuestas del candidato. Coincidieron todas las decisiones y la máxima discrepancia temporal fue inferior a una millonésima de segundo. En el segundo banco se reprodujeron las decisiones a partir de las entradas guardadas.

## Cómo interpretar las pruebas

Cada banco tiene 960 archivos de 48 manos simuladas diferentes, con 20 variantes dependientes por mano. Son 384 recuperaciones y 576 controles. Entre las recuperaciones hay 96 rápidas, 192 de 6 a menos de 8 s y 96 de 8 a 8,5 s. Los dos bancos comparten simulador y distribución de tiempos. Se evaluaron por separado porque los resultados del primero sirvieron para orientar la revisión. La unidad del remuestreo es la mano completa.

El T90 se cuenta desde que el dedo del operador empieza a retirarse. La ventana retrospectiva llega hasta 9,90 s después. Por debajo de 8 s se exige error absoluto menor de 0,5 s. Desde 8 s se informa la categoría prolongada tras el cruce. En controles, cualquier respuesta es una falsa alarma. Las respuestas prematuras también se penalizan. Se registran por separado las confusiones de lado. El error medio se calcula solo entre las cifras emitidas, por lo que debe leerse con su cobertura y con la comparación entre cifras comunes.

**Límite del estudio.** Estos resultados describen el simulador. Faltan secuencias reales emparejadas de captura directa y video comprimido del iPhone con una referencia de tiempo independiente. No se usó la reserva 2.1.5 ni se modificó el motor de la app. No hay validación clínica.

## Ejecución

Se emplearon cuatro GPU NVIDIA L4 de Google Cloud, 25.600 pasos y 4.096.000 presentaciones de perfiles reutilizados. El cómputo con espera se estimó en USD 0,204, con acumulado estimado de USD 36,45. No equivale al importe facturado. Se verificó el retiro de dos trabajos, el depósito y la cuenta temporal, con los mismos servicios y roles que al inicio.

[Protocolo](Plan.md) · [Decisión inicial](Decision436.md) · [Análisis de los fallos](Informe436.md) · [Plan de la revisión](Plan436R.md) · [Entrenamiento GPU](nube/README.md) · [Reproducción](Reproducir.md) · [Resultados iniciales](Resultados436.json) · [Segunda prueba](Resultados436R.json)

## Siguiente experimento propuesto

1. **438 · Decisión de cruce.** Entrenar un comparador temporal con pares que comparten el inicio y difieren solo en la parte final. Al usarlo, comparar la toma con una detención predicha desde su propio inicio. Prohibir el acceso a la pareja real durante la lectura.
2. **439 · Diferencias locales.** Comprobar si la separación observada tras el cruce pertenece al área comprimida, la falange, la periferia o el fondo. Intercambiar las regiones externas entre tomas emparejadas para detectar dependencia de artefactos del simulador.
3. **440 · Pérdida de información.** Comparar los cuadros originales con CRF 18 y 28 de la misma escena. Entrenar la alerta sobre degradación de la huella en el tejido y medir si añade algo a la alerta actual de imagen completa.
4. **441 · Elección del reloj.** Estimar el riesgo de empeorar una lectura previa por más de 0,1 s y el de pasar de acierto a error al corregirla. Evaluar ambos riesgos por mano. Separar el aprendizaje del cruce del aprendizaje del tiempo.
5. **442 · Prueba externa.** Congelar la decisión y usar manos nuevas, variando de manera independiente iluminación y movimiento. Conservar un grupo de teléfonos reales sin usar para ajuste y comparar una captura directa con la versión comprimida de la misma toma cuando estén disponibles.

Pasaron 51 pruebas automáticas. Se verificaron los dos paneles sin conexión a anchuras de 320, 390, 768 y 1.200 píxeles.
