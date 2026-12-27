# Capilar 666 · Cuándo se puede distinguir el tejido de la luz

[Explorar un caso interactivo](Capilar666.html) · [Auditar la luz](Estres666.md) · [Revisar el color ideal](Calibracion666.md) · [Comparar las redes](Supervivencia666.csv)

**Se mantiene 663C para Directa 570.** Los nuevos lectores operables con señales de cámara no superaron la exigencia de mejorar la cobertura sin alarmas adicionales. Los ejercicios con color ideal tienen acceso a información interna del simulador. El teléfono carece de esa referencia. No se modificó la aplicación instalada. Todo el estudio es sintético.

## Qué propuso Fable y qué comprobamos

Se consultó a Claude Fable 5.2 con esfuerzo xhigh mediante Claude Code. Recibió el informe de 665, las reglas de 663C, la arquitectura de 661 y las 58 filas de la auditoría de residuo. La siguiente es una síntesis crítica de la revisión y de las verificaciones posteriores.

- **El requisito de residuo puede excluir sistemáticamente los tiempos largos.** Fable propuso ampliar el análisis a todas las exposiciones del grupo general. En las 73.728 secuencias, incluso con color ideal, pasarían el corte de rescate solo 864 de las 5.760 llegadas de 6 a 8 s y ninguna de las 2.304 de 7,5 a 8 s. Aun así, solo 23 llegadas lentas fallaron exclusivamente ese filtro. Por eso modificarlo de forma aislada tiene poco alcance.
- **Separar la información disponible de la capacidad de la red.** Fable propuso comparar el mismo aprendizaje con el color real del simulador, la reconstrucción y solo el nivel final. Entrenamos ocho redes pequeñas. La diferencia entre color ideal y reconstruido fue grande. Esto no demuestra que se pueda recuperar toda la información a partir de una cámara.
- **Buscar atajos del simulador.** Fable planteó que el orden de escenas, la baja diversidad de curvas y las clases de iluminación podrían facilitar la clasificación. No se encontró que los identificadores entraran en la red. Sí comprobamos una fuerte dependencia de la forma de simular la luz. La proporción de controles es una elección experimental. Las tasas de error no representan una población de pacientes.
- **Tratar el cruce como un evento que puede no observarse.** Probamos una versión resumida de esta propuesta con censura, sin los vetos del lector histórico. Queda pendiente aprender sobre todos los mapas temporales brutos y calibrar por familia el riesgo de emitir una cifra. No se presupone que una abstención implique T90 prolongado.

Dos precisiones cambian la interpretación de la crítica. El corte no excluye universalmente todas las recuperaciones de 6 a 8 s. También se necesita que la perturbación engañe al conjunto de señales observadas para hacer indistinguibles dos escenas. Un cambio uniforme que llega a los ocho testigos podría detectarse.

## El reloj interno ya contiene información

De 5.760 exposiciones generales con recuperación de 6 a 8 s, 663C fecha 2.325. Otras 1.321 no superan la entrada heredada y 2.114 quedan sin fecha más adelante. Entre las 3.435 sin cifra, 661 propondría un tiempo correcto en 3.184 **si se conociera de antemano qué casos son recuperaciones**. Esta selección usa la verdad del simulador. Aceptar todas las propuestas en ventana tras la entrada daría además 13.498 falsos positivos y 839 anticipaciones generales nuevos. [Desglose por exposición y etapa](Techo666.csv).

La prueba en [512 familias nuevas](Estres666.md) muestra por qué acertar los segundos puede ser engañoso. Al acercar a un cuarto la desviación espectral de la compensación respecto a la coincidencia perfecta, las falsas alarmas aumentaron de 28 a 176. De ellas, 172 quedaron a menos de 0,5 s del tiempo de la otra escena, aunque el control jamás cruzaba el 90 %. Con compensación exacta, las 512 parejas produjeron entradas idénticas byte a byte. Es un límite construido a propósito para detectar errores de atribución.

## Piloto de tiempo hasta el cruce

Se separaron por familia tres grupos históricos de 36.864 secuencias. Se ajustó en g659 y h659, se calibró en e664 y f664 y se evaluó en g665 y h665. Los bancos ya habían sido examinados en otras rondas. Esta comparación es retrospectiva. En cada entrada se promedian dos redes de 96 y 64 unidades ocultas, con 28 épocas y semillas 6661 y 6662. La función de pérdida suma la log-verosimilitud negativa y seis veces el promedio del error cuadrático de la distribución acumulada. [Protocolo](Piloto666.md) y [código](supervivencia666.py).

La tabla compara reemplazos completos. Se deja fijo para cada modelo el umbral que respetó los recuentos de 663C en calibración. En la evaluación hay 4.608 llegadas, incluidas 2.880 lentas, 27.648 controles y 4.608 casos que siguen pendientes a los 8 s. Las alarmas nuevas se cuentan por identidad frente al lector de referencia.

| Entrada | Lentas con cifra | Aciertos lentos | Aciertos totales | Error medio con cifra | FP totales | FP nuevos | Anticipaciones |
|---|---:|---:|---:|---:|---:|---:|---:|
| 663C actual | 1.187 | 1.162 | 2.064 | 0,102 s | 346 | 0 | 16 |
| Solo nivel final | 59 | 38 | 38 | 0,729 s | 53 | 46 | 33 |
| Perfil de color reconstruido | 930 | 877 | 1.419 | 0,177 s | 366 | 236 | 10 |
| Señales ópticas, físicas y temporales | 1.296 | 1.245 | 2.083 | 0,181 s | 369 | 247 | 11 |
| Perfil de color ideal, inaccesible | 2.877 | 2.877 | 4.602 | 0,038 s | 3 | 3 | 27 |

La entrada multivariable ganó 83 aciertos lentos y perdió 64 en tiempos menores de 6 s. Eliminó 224 falsas alarmas y produjo 247 diferentes. El aumento neto fue de 23 y el error medio entre los casos fechados empeoró. La [regla alternativa que solo amplía la cobertura](Supervivencia666.csv) añadió un acierto, una alarma y ninguna medición lenta al usar las señales multivariables. El modelo de perfil ideal que solo amplía 663C añadió 1.473 aciertos lentos sin alarmas adicionales en este banco. El dato sirve para estudiar la información perdida.

## Qué cambiaría al medir una señal adicional

Simulamos una cámara lineal hipotética con cuatro muestras por instante, separadas por 1/60 s, y una sola fuente de luz en secuencia apagada, encendida, encendida, apagada. Se restan las medias con y sin la segunda fuente. Las secuencias de reposo y recuperación se interpolan por separado. Cada familia presenta una llegada, una parcial y una tardía, con la misma imagen pasiva por construcción. El margen se fijó en 1.024 familias del motor 590 antes de aplicarlo a otras 1.024 del 596. Los niveles comparten las mismas familias. El sensor y las velocidades de conmutación son supuestos matemáticos. No se probó su viabilidad en un iPhone.

| Luz de prueba en 596 | Aciertos en llegadas | Alarmas en parciales | Anticipaciones | Familias con los tres resultados correctos |
|---|---:|---:|---:|---:|
| Independiente sin ruido añadido | 590 | 0 | 0 | 590 |
| Independiente con ruido | 539 | 0 | 3 | 537 |
| Con movimiento y reflejo local | 84 | 11 | 15 | 79 |
| Con la mitad de la compensación compartida | 539 | 3 | 40 | 503 |
| Con toda la compensación compartida | 539 | 559 | 559 | 0 |

Una segunda observación puede romper la ambigüedad si aporta información independiente. Cuando comparte el mismo engaño, vuelve a fallar. El movimiento sigue siendo una limitación importante. [Todas las condiciones y duraciones](Intervencion666.csv).

## Próxima decisión

Priorizar una prueba con señales de cámara directa que permita comprobar si una referencia independiente realmente conserva información del tejido. Antes de cambiar la captura, entrenar con la misma perturbación aplicada tanto a recuperaciones como a controles, retirar un mecanismo completo del entrenamiento y medirlo solo al final. Mantener una condición de copia exacta y otra de control con variaciones próximas a la copia. Examinar cuántas familias nuevas reciben una primera medición correcta. Mantener el T90, el reloj desde la retirada y el veto de nuevas alarmas.

## Reproducción

Se utilizó CPU local. Las auditorías históricas requieren los resultados de 653 y 660 en build, incluidas las matrices ópticas. La prueba de estrés y la intervención generan sus propias familias con el código del repositorio. Desde Research/Ciclos666, con el Python del proyecto, ejecutar lo siguiente.

```bash
source entorno.sh
"$P" -B techo666.py
"$P" -B calibracion666.py
"$P" -B compensacion666.py --workers 6
"$P" -B intervencion666.py
"$P" -B supervivencia666.py
"$P" -B visor666.py
"$P" -B -m unittest discover -p 'pruebas*.py'
```

Las salidas se escriben en build/ciclos666. Los pesos guardados corresponden a este piloto y permanecen separados del modelo actual. Se reprodujeron los cortes y la tabla del aprendizaje en una segunda ejecución.
