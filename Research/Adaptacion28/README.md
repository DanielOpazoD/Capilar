# Capilar 28 · Cuándo usar la luz de la falange

**Decisión de ingeniería, 16 de diciembre de 2026.** Mantener las cuatro variantes en el laboratorio. El detector identifica mejor los destellos compartidos. La mejora en el conteo es menor y se invierte cuando el relleno simulado dura seis segundos o más. El motor Swift para iPhone y macOS sigue igual. Ningún resultado de esta ronda tiene validación clínica.

Se mide el T90 del pulpejo presionado desde que empieza la retirada del operador. La referencia del simulador es el instante en que se ha recuperado el 90 % de la fracción de sangre simulada. La falange sirve como testigo de la iluminación. La posición y el reloj los obtiene el lector a partir del MP4. No recibe el tiempo verdadero, el tipo de cámara ni la condición simulada.

## Qué cambió en el resultado

Los 13.872 videos nuevos aceptados por la verificación se distribuyen entre desarrollo y calibración (4.356) y siete pruebas (9.516, en 1.272 escenas). Cada escena aporta varias grabaciones relacionadas. Se descartó y se regeneró antes de puntuar un lote de 1.440 por reutilizar ruido de cámara entre variantes. Se excluyó la reserva 2.1.5. Los bancos históricos de 26 y 27 se utilizaron sólo para desarrollo.

**Comparación retrospectiva.** Se volvió a aplicar el modelo final, sin reajustes, a los siete bancos. La tabla permite ver el efecto de las decisiones de ingeniería. Los primeros bancos guiaron las hipótesis posteriores. La última prueba con 1.440 videos conserva su propio resultado independiente.

| Versión | Señales leídas de 6.648 | Error absoluto medio | Aciertos < 0,50 s | Errores > 1,50 s | Falsos positivos de 2.868 |
|---|---:|---:|---:|---:|---:|
| 27 | 4.462 (67,1 %) | 0,936 s | 2.029 | 900 | 213 (7,4 %) |
| 28 | 4.462 | 0,842 s | 2.084 | 765 | 213 |
| 28B | 4.462 | 0,846 s | 2.099 | 771 | 213 |
| 28C | 4.462 | 0,849 s | 2.117 | 787 | 213 |
| 28D | 4.462 | 0,843 s | 2.115 | 776 | 213 |
| 28D con filtro | 4.282 (64,4 %) | 0,833 s | 2.049 | 720 | 137 (4,8 %) |
| 28D con doble filtro | 4.056 (61,0 %) | 0,813 s | 1.974 | 652 | 105 (3,7 %) |
| 28D con filtro estricto | 3.934 (59,2 %) | 0,807 s | 1.920 | 628 | 86 (3,0 %) |

El error medio se calcula sobre las señales leídas. Las abstenciones cuentan como oportunidades perdidas. En 28D el 47,4 % de las lecturas y el 31,8 % de todas las señales quedaron por debajo de 0,50 s. El percentil 90 del error fue de 2,004 s. Un falso positivo es una cifra emitida en un control sin relleno. Las cuatro variantes principales conservan la admisión de 26C usada por 27, de ahí que sus falsos positivos y su cobertura sean idénticos por construcción. Los filtros retiran lecturas y cambian la población usada para calcular el error.

Hay 347 aciertos ganados y 261 perdidos frente a 27. El cambio medio en el error de 28D frente a 27 fue de −0,093 s, con intervalo descriptivo del 95 % de −0,111 a −0,076 s. Se remuestrearon 10.000 veces las escenas completas dentro de cada banco. Las proporciones de los escenarios son de diseño y no estiman la frecuencia de estos problemas en personas.

### Qué pasa con los rellenos lentos

| T90 simulado | Señales | Leídas | Aciertos 27 → 28D | Error medio 27 → 28D |
|---|---:|---:|---:|---:|
| Menos de 3 s | 2.143 | 1.243 | 620 → 649 | 1,188 → 1,001 s |
| 3 a menos de 4 s | 978 | 647 | 283 → 303 | 0,919 → 0,781 s |
| 4 a menos de 5 s | 988 | 691 | 301 → 317 | 0,875 → 0,738 s |
| 5 a menos de 6 s | 991 | 745 | 356 → 403 | 0,704 → 0,617 s |
| 6 s o más | 1.548 | 1.136 | 469 → 443 | 0,859 → 0,916 s |

Con guante, el error medio bajó de 0,923 a 0,819 s en 2.237 lecturas. Sin guante, pasó de 0,949 a 0,866 s en 2.225. Con dedo vecino pasó de 1,003 a 0,904 s en 2.098. Las comparaciones se hacen sobre cada grupo y no demuestran que el guante mejore la medición. En los bancos de iluminación general y habitual 28D perdió cuatro y siete aciertos respectivamente.

## Cuándo confiar en el testigo

1. **28.** Se obtienen 25 parches de la yema, 18 de la falange próxima y 9 de la siguiente franja. Se estima la densidad óptica aparente, el contraste centro-periferia y cuánto de una serie puede predecirse usando la otra en bloques temporales omitidos. Cuatro redes estiman la duración de la luz de cada región por separado. Se combinan con el detector de coincidencia. La cuarta fila de la falange queda fuera de estos descriptores. La admisión y los lectores históricos conservan sus entradas originales.
2. **28B.** Un segundo modelo estima si hay un foco localizado en la yema. Con índice de foco q y de coincidencia c, el tiempo es (1−q) × 27 + q × [(1−c) × P + c × S]. P estima el tiempo a partir de la yema y S usa también la falange. Una pérdida por recorte de más del 50 % de cualquier canal del testigo hace que se utilice P. Si el seguimiento falla, se mantiene la abstención. El peso de S no mide la probabilidad de acertar.
3. **28C.** Se buscan cambios breves a tres escalas. Se estima la presencia de luz sin destello añadido, destellos desfasados o simultáneos. El nuevo índice es la probabilidad de simultaneidad más el índice anterior multiplicado por la probabilidad de ausencia de destello.
4. **28D.** Una apertura morfológica de 2,4 s extrae picos breves de brillo en cada parche y canal. Se vuelven a calcular P y S con sus trazas corregidas. El índice de destello decide cuánto mezclar la lectura original y la corregida. El algoritmo conserva el tiempo de retirada, la contribución de 27 y los rechazos. Una prueba de bordes protege el inicio de las curvas monótonas.

### Qué demostró cada prueba

* [28](Plan.md) obtuvo 0,864 s en el factorial ciego frente a 0,872 s de la combinación fija de los mismos lectores. La diferencia fue incierta. Al variar el sensor y el movimiento del foco, los errores respectivos fueron 0,984 y 0,982 s. El clasificador de coincidencia alcanzó áreas ROC de 0,734 y 0,673. El coeficiente del estimador auxiliar de utilidad quedó en cero.
* [28B](PlanB.md) dio al lector asistido un peso medio de 47,1 % con ritmos compartidos, 30,7 % con ritmos distintos y 21,2 % cuando sólo la yema recibió el foco. En 983 lecturas de contraste, el error fue 0,905 s frente a 0,917 s si se fija c en 0,5. Diferencia de −0,012 s con intervalo del 95 % de −0,020 a −0,004 s. En 382 lecturas de iluminación habitual, 27 obtuvo 0,458 s y 28B, 0,464 s.
* [28C](PlanC.md) pasó de 446 a 548 clasificaciones correctas de 649 en reflejos con el mismo decaimiento y destellos de forma inédita. El área ROC subió de 0,738 a 0,940. El intervalo del 95 % de la ganancia fue de 0,172 a 0,232. El error de T90 frente a 28B pasó de 1,104 a 1,115 s en 434 lecturas. Identificar la luz y medir el relleno son tareas diferentes.
* [28D](PlanD.md) se probó con 1.080 señales y 360 controles nuevos. Con destello, el cambio frente a 28C en 436 lecturas fue de −0,014 s, intervalo de −0,037 a +0,009 s. Sin destello, en 227 lecturas fue de +0,002 s, intervalo de −0,0003 a +0,0055 s. En las 663 lecturas el error pasó de 1,135 s en 27 a 1,014 s en 28C y 1,005 s en 28D. Hubo 256, 276 y 272 aciertos, respectivamente, con 42 falsos positivos. El filtro estricto bajó a 18 a costa de perder 29 de los 272 aciertos. La mejora incremental de la corrección sigue sin confirmarse.

Los intervalos exploratorios individuales del 90 % de 28 sólo contuvieron la referencia en 806 de 1.092 lecturas del primer factorial y en 275 de 415 al cambiar el sensor. Al recalibrar 28B en un conjunto separado, el intervalo contuvo 890 de 983 en contraste, con un ancho mediano de 3,88 s, y 375 de 382 en habitual. Son demasiado amplios para garantizar un error inferior a medio segundo. Los intervalos de 28 y 28B no se aplican a 28C ni a 28D.

## Revisión independiente y controles negativos

Fable 5.2 revisó código y resultados simulados en dos consultas con el parámetro de esfuerzo máximo. Se implementaron dos controles a partir de sus propuestas.

* [Intercambiar las decisiones](permutar28.py) entre variantes de la misma escena, conservando el campo, las redes y la admisión de cada receptor. Se calculó la pérdida esperada bajo todas las permutaciones, incluida la identidad. En 648 lecturas de contraste usar la coincidencia del propio video ahorró 0,011 s, intervalo de 0,006 a 0,016 s. En los destellos dobles la ventaja al permutar conjuntamente ambos índices fue incierta. En el factorial final fue de 0,006 s, intervalo de −0,008 a 0,019 s. La mejora conjunta frente a 27 no se puede atribuir íntegramente al ajuste por video.
* [Proyectar el color](proyeccion28.py) sobre la normal a una dirección fija de recuperación y a la variación neutra. Se comparó la coherencia entre testigos pares e impares y su relación con la yema. En 256 pares de matrices ideales con igual ritmo de luz y perfusión, el área ROC fue 0,952. Con mezcla entre canales bajó a 0,711 y con señales colineales a 0,512. Para distinguir ritmos compartidos en MP4, la proyección sola obtuvo 0,525 en el primer factorial, 0,542 al cambiar el sensor y 0,669 en destellos dobles. Se descartó como criterio único.

## Reproducción local

Se utilizaron Python 3.12, NumPy, SciPy, scikit-learn, joblib, PyTorch, OpenCV, FFmpeg con libx264 y Node. Se necesitan el entorno y los artefactos locales de las rondas 24 a [27](../Densidad27/README.md), incluidos los modelos de confianza y los bancos de desarrollo. Los pesos, cachés, grabaciones y el visor con los MP4 incrustados permanecen fuera de Git. El repositorio conserva los generadores, las pruebas, las huellas de los modelos y las tablas agregadas.

Desde esta carpeta, con el entorno de investigación activado y un nombre de salida nuevo para el JSON individual, se puede ejecutar lo siguiente.

```bash
python3 analizar28.py /ruta/grabacion.mov /ruta/medicion.json
./verificar.sh ../../build/r28 ../../build/r28/salidas
./reproducir.sh ../../build/r28-replica
```

El primer comando decodifica hasta 40 s y requiere al menos 10 s de seguimiento tras la retirada. El segundo verifica las huellas, vuelve a calcular las métricas y contrasta 34 archivos individuales con los lotes. Genera Capilar.html, Siete-bancos.csv y los CSV por ensayo. El tercero inicia otra generación y entrenamiento en una carpeta nueva. La verificación original incluyó 14 pruebas automáticas y 501 comparaciones en videos individuales.

Los [resultados conjuntos](datos/resumen.json), [primer examen](datos/resultados.json), [réplica](datos/confirmacion.json), [destellos](datos/destellos.json), [corrección](datos/correccion.json), [permutaciones](datos/permutaciones.json) y [proyección](datos/proyeccion.json) permiten revisar los denominadores. Todos los resultados de rendimiento proceden de simulaciones. Falta confirmar el comportamiento en grabaciones reales con referencias independientes, especialmente con recuperación lenta y cambios de cámara.
