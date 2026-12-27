# Capilar 26 · Separar relleno y reflejo

15 de diciembre de 2026. Laboratorio Python, exclusivamente de investigación. El motor Swift de macOS y iPhone conserva el T90 de color desde el inicio de retirada del operador. Aquí la referencia programada es el T90 de recuperación de la fracción de sangre en el pulpejo simulado. El color de una cámara puede tener otra cinética. Todas las cifras de rendimiento proceden de videos sintéticos. No hay validación clínica ni comparación con seres humanos en esta ronda.

**Decisión.** Mantener 26C como candidato de investigación para comparar en futuras rondas. Mejoró los aciertos en seis perfiles de cámara en el examen cruzado. Todavía tiende a acercar los tiempos extremos a la media y sigue parte del reflejo. No autoriza introducir una cifra nueva en el teléfono.

## Examen de relojes cruzados

El [protocolo](Cruzados.md) y las [huellas](congelado.sha256) preceden a la generación. La auditoría previa sugirió 26C y motivó someterlo a un examen separado. Se intercambian dos duraciones de todo el rango entre relleno y reflejo. Hay 336 escenas, cada una con tres recuperaciones y dos controles. Cada video tiene ruido de sensor independiente. La mitad de las escenas usa la misma ley de evolución para sangre y luz. Las versiones de una escena comparten anatomía y trayectoria, por lo que el remuestreo se hace sobre escenas completas. [Resultados íntegros](datos/relojes.json).

| Método | Lecturas / 1.008 | Aciertos < 0,50 s | Error medio absoluto | P90 del error | Falsos positivos / 672 |
|---|---:|---:|---:|---:|---:|
| Capilar 25 | 617 | 295 | 0,718 s | 1,671 s | 1 |
| 26A | 617 | 338 | 0,582 s | 1,251 s | 1 |
| 26B | 613 | 352 | 0,566 s | 1,303 s | 0 |
| **26C** | **669** | **382** | **0,570 s** | **1,321 s** | **0** |
| 26D | 622 | 349 | 0,574 s | 1,268 s | 0 |
| 26E | 563 | 324 | 0,562 s | 1,234 s | 0 |

Una cifra en un control sin relleno es un falso positivo. Las abstenciones en señales reducen la cobertura y cuentan como objetivos incumplidos. Los errores en segundos se calculan entre las lecturas emitidas. Un cero en los controles observados no garantiza cero falsos positivos en nuevos videos.

* Cobertura del 61,2 % al 66,4 %. Aciertos entre las lecturas del 47,8 % al 57,1 %. Aciertos sobre todas las señales del 29,3 % al 37,9 %. Diferencia de 8,63 puntos, intervalo del 95 % por remuestreo de 336 escenas de 5,56 a 11,71 puntos.
* En las 613 lecturas compartidas, el error medio absoluto pasó de 0,704 a 0,566 s. De las 56 incorporadas, 30 cumplieron el objetivo. Se perdieron cuatro, todas con error ≥ 0,50 s en 25.
* En 168 parejas cruzadas con las dos lecturas, 26C ordenó correctamente 153 (91,1 %, objetivo ≥ 95 %). En 200 parejas con y sin reflejo, el desplazamiento absoluto mediano fue 0,296 s (objetivo ≤ 0,20 s). Sólo 78 estuvieron dentro de 0,20 s. Esta diferencia incluye el ruido independiente de las dos grabaciones.
* Regresión descriptiva sobre las 419 lecturas cruzadas de 26C. Un segundo más de T90 de sangre se asoció con 0,800 s más en la estimación (intervalo 0,761–0,839). Para el brillo el coeficiente fue 0,062 (0,023–0,103). La pendiente de sangre queda por debajo de 0,95 y el intervalo del brillo rebasa 0,10. Los coeficientes se refieren a casos leídos y no describen a los rechazados.
* En 629 controles con observación suficiente, las salidas crudas correlacionan con el tiempo del brillo (r = 0,099 y 0,123). Los filtros impidieron que 26C emitiera cifras en los 672 controles. El detector y el estimador tienen que evaluarse por separado.

| Perfil simulado | Lecturas 25 → 26C sobre 168 | Aciertos 25 → 26C | Error medio 26C |
|---|---:|---:|---:|
| Fija | 152 → 152 | 81 → 91 | 0,471 s |
| Automática | 123 → 137 | 72 → 99 | 0,402 s |
| Cálida | 122 → 141 | 62 → 76 | 0,600 s |
| Curva de luminancia | 108 → 117 | 32 → 54 | 0,799 s |
| Mezcla de canales | 52 → 54 | 22 → 27 | 0,599 s |
| Balance variable | 60 → 68 | 26 → 35 | 0,648 s |

## Qué se implementó

1. **26A** registra 25 parches del pulpejo y 36 de la falange. Extrae 79 descriptores por instante. Tres redes convolucionales comparten filtros a lo largo de 72 posiciones en tiempo logarítmico. Predicen una curva suavizada de llegada al T90 y otra de déficit. La integral de la primera da la duración. La combinación con 25 usa 70 % de red y 30 % del estimador previo, con la misma admisión. El aprendizaje con y sin la pérdida entre parejas no mostró una ventaja sistemática en el primer ensayo.
2. **26B** separa la estimación de duración del reconocimiento de señal. Aprende con 3.025 secuencias de 730 escenas positivas. Añade un veto por gran desacuerdo con el lector anterior. Mezcla 75 % de la duración condicionada y 25 % de 26A. No puede recuperar rechazos de 25. Las tres redes que sólo usan señales pueden producir duraciones plausibles cuando no hay relleno.
3. **26C** conserva 26B e intenta recuperar rechazos con apoyo temporal, contraste cromático en 25 zonas frente a 36 testigos, amplitud y concordancia de tiempos. Los dos detectores se calibraron contra los máximos en controles sin señal. Los rescates no tienen un intervalo propio calibrado.
4. **26D** contrasta los colores originales con una segunda hipótesis de respuesta de cámara. **26E** aplica un veto cromático también a los casos previamente admitidos. El coste de cobertura fue alto. Los intervalos experimentales de A, B y E se obtienen en una calibración separada y no tienen garantía de cobertura en otras cámaras.

## Desarrollo y límites observados

Se produjeron 11.672 videos en total. Incluyen todas las etapas de aprendizaje, calibración, desarrollo y examen. Los conjuntos de comparación están separados por semilla de escena. No se usó la reserva 2.1.5. Las variantes de una misma escena no son pacientes independientes.

| Etapa | Qué se aprendió |
|---|---|
| [Primer examen](Plan.md) · [métricas](datos/ensayo.json) | En 840 señales, 26A pasó de 309 a 376 aciertos, con 584 lecturas en ambos casos. El primer intento de ampliar la admisión añadió un falso positivo, por lo que se descartó. |
| [Réplica](Replica.md) · [métricas](datos/replica.json) | En 672 señales, 26B pasó de 147 a 172 aciertos frente a 25, con dos lecturas menos. En ≥ 6 s cayó de 21 a 19. De 393 abstenciones, 251 fueron por evidencia insuficiente y 98 por localización. [Diagnóstico](datos/diagnostico.json). |
| [Cámaras emparejadas](Camaras.md) · [métricas](datos/camaras.json) | Al variar únicamente la deriva, 26B perdió 35 lecturas y ganó 22. Las 53 comunes cambiaron 0,295 s de mediana. 26C recuperó 23 lecturas, sólo 6 dentro de medio segundo. |
| [Cuatro sensores](Sensores.md) · [métricas](datos/sensores.json) | En 672 señales, 26D pasó de 161 a 199 aciertos frente a 25. Hubo un falso positivo en 288 controles, frente a tres en 25. También 26C produjo uno. |
| [Auditoría](Auditoria.md) · [métricas](datos/auditoria.json) | En 840 señales, 25 logró 274 aciertos, 26C llegó a 347 y 26E a 294. Ninguno dio cifras en 600 controles. 26E fue el contraste predefinido y perdió 43 lecturas frente a 25. El intervalo de diferencia de aciertos incluyó cero. Sus intervalos de tiempo cubrieron 440/493 valores y tuvieron una anchura mediana de 1,972 s. |

En la auditoría, 26C mejoró con guantes (153 → 188 aciertos en 448 señales) y con un dedo vecino (131 → 159 en 427). Perdió tres aciertos entre 4 y 5 s (32 → 29 en 90) y dos en iluminación mixta. Los aciertos de 5 a 6 s subieron de 52 a 70 sobre 126. No se compararon estas cifras con conteo humano.

## Revisión independiente

Se hicieron dos revisiones de lectura con Claude Fable 5.2 y la opción de esfuerzo máximo de la CLI. Se compartió una copia del código y resultados sintéticos. La ejecución de pruebas y las decisiones se hicieron localmente.

* La primera identificó posibles atajos entre duración del reflejo y etiqueta, dependencia de la respuesta de cámara y contracción de tiempos extremos. La segunda señaló el vacío de controles intermedios, el ruido común dentro de cada escena y la falta de una prueba adicional sin entrenamiento por parejas. El último banco incorpora 383 nulos con brillo de 2 a menos de 5,8 s y ruido propio por video.
* Se verificaron las [exclusiones de entrenamiento](datos/integridad.json) contra los archivos y las reglas de seguimiento. De 1.440 secuencias iniciales quedaron 1.376. Se perdieron diez grupos enteros y ocho quedaron parciales. De 576 secuencias para contraste se usaron 551. El coste congelado de las parejas incluye comparaciones consigo mismas en el divisor. Se documentó para conservar la reproducción exacta. El parámetro alpha de la regresión logística funcionó en la versión local de scikit-learn.
* [Ablación adicional](datos/ablacion.json). Al retirar simultáneamente la interpolación entre miembros de una escena y la pérdida entre parejas se pasó de 351 a 388 aciertos en 613 lecturas con idéntico soporte. La diferencia mediana al añadir brillo aumentó de 0,298 a 0,368 s. Es un análisis exploratorio de la red sola y modifica dos componentes a la vez.
* Las primeras series reutilizan ruido y ciertos perfiles tonales del simulador. El estimador espectral incorpora hipótesis de cámara próximas a las de entrenamiento. Las series tempranas pueden cambiar bruscamente la pose al llegar a 9 s. En el examen cruzado se evita ese salto. Persisten la misma familia de anatomías, la dirección de retirada y la misma resolución. Hay que probar otras geometrías y datos reales con referencias independientes antes de extraer conclusiones sobre personas.

## Uso local y reproducción

Desde esta carpeta se requiere Python 3.12 con NumPy 2.5.5, SciPy 1.18.1, scikit-learn 1.10.0, joblib 1.6.0, OpenCV 5.1.0 y PyTorch 2.15.0. También FFmpeg con libx264 y Node. La evaluación de una grabación con el lector de investigación requiere al menos 10 s de seguimiento desde la retirada, con límite de entrada de 40 s. Las hipótesis temporales pueden dar tiempos diferentes. Los JSON distinguen cada rama.

```sh
python3 analizar26.py archivo.mp4 lectura-nueva.json
./verificar.sh ../../build/r26 ../../build/r24 ../../build/r26/salidas
python3 probar_video26.py ../../build/r26 ../../build/r26/salidas
./reproducir.sh ../../build/r26-replica ../../build/r24 ../../build/r25
```

La variable PYTHON permite cambiar el intérprete en los scripts. La reproducción completa necesita la instalación de PyTorch en ese intérprete o en PYTHONPATH. Usa una carpeta de salida nueva. Son necesarios los pesos locales de confianza de las rondas [24](../Optica24/README.md) y [25](../Temporal25/README.md). Los videos, cachés y pesos no se incluyen en Git. La verificación vuelve a puntuar las predicciones guardadas, compara los JSON y prueba los visores locales. Las diferencias de códec o biblioteca pueden alterar los resultados. La comprobación de huellas se ejecuta desde la raíz del repositorio con `shasum -a 256 -c Research/Temporal26/congelado.sha256`.
