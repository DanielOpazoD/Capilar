# Capilar 394b · Mejor color, ¿mejor reloj?

**Con este lector, guardar el contraste antes de comprimir ayudó a reconocer qué película del par se recuperaba, pero empeoró la estimación temporal.** A 4 Hz, el detector ordenó bien los 100 pares. Aplicado a una sola película, produjo ocho falsas alarmas y solo acertó en dos de las 50 recuperaciones de menos de 8 s. No se incorpora esta regla al lector 394.

[Protocolo previo](Protocolo394b.md) · [Resultados y predicciones por mano](Reloj394b.json) · [Programa](reloj394b.py) · [Pruebas](pruebas394b.py)

## Qué se midió

Se usaron las 100 manos históricas de [391](Color391.md), con 100 recuperaciones de 6 s o más y otras tantas detenciones bajo iluminación descendente. Las dos películas de cada mano compartían luz, movimiento y comienzo de la trayectoria. El centro nominal del tejido y la retirada eran conocidos. La prueba empieza después de resolver esos pasos. No se usó el banco nuevo de 390, ni imágenes del iPhone, ni la reserva 2.1.5.

Se comparó un único contraste central leído de tres formas.

- **MP4** mide directamente el video H.264 a CRF 28.
- **Fusión 2 Hz** usa ese MP4 junto con 19 valores cuantizados del contraste previo al códec. Solo la reconstrucción del perfil es causal por ventana.
- **Captura 4 Hz** emplea los 38 valores cuantizados antes del códec. El error respecto del contraste original se reduce al redondeo. Siguen presentes la luz y el movimiento simulados.

Los tres relojes se ajustaron por separado con un mismo procedimiento fijo de regresión de núcleo. En cada rotación, 60 manos entrenan, 20 calibran y 20 se examinan. Cinco rotaciones producen una predicción por video fuera de su propio ajuste y calibración. Las dos ramas de cada mano quedan juntas. El lector ve una sola trayectoria de contraste, sin pareja ni identificadores. Las predicciones usan las 38 ventanas hasta 9,75 s. El experimento mide lecturas retrospectivas.

## 1. El reloj en las mismas 100 recuperaciones

Se pide un tiempo aunque el detector hubiera rechazado el video. Esto permite atribuir los cambios a la estimación temporal en un conjunto fijo. El acierto estricto exige error menor de 0,5 s y situarse en el lado correcto de los 8 s.

| Indicador | MP4 | Fusión 2 Hz | Captura 4 Hz |
|---|---:|---:|---:|
| Error absoluto medio | 0,824 s | 0,858 s | 0,874 s |
| Error medio de 6 a menos de 8 s, 50 manos | 0,831 s | 0,879 s | 0,888 s |
| Error medio desde 8 s, 50 manos | 0,817 s | 0,838 s | 0,860 s |
| Aciertos estrictos | 22 | 21 | 21 |
| Aciertos estrictos de 6 a menos de 8 s | 13 | 10 | 12 |
| Aciertos estrictos desde 8 s | 9 | 11 | 9 |
| Sesgo de 6 a menos de 8 s | +0,765 s | +0,813 s | +0,821 s |
| Sesgo desde 8 s | −0,741 s | −0,749 s | −0,774 s |
| Sesgo conjunto | +0,012 s | +0,032 s | +0,023 s |

La referencia constante, la mediana del tiempo de los casos de aprendizaje de cada rotación, obtuvo un error medio de 0,923 s. Los tres brazos mejoran esa referencia en la partición principal. Los sesgos contrapuestos quedan ocultos al combinar los dos grupos.

**Comparación principal fijada antes del ensayo.** Frente al MP4, el error absoluto con captura a 4 Hz aumentó en 59 manos y disminuyó en 41. La diferencia media fue +0,050 s, con intervalo descriptivo del 95 % de +0,006 a +0,095 s. A 2 Hz la diferencia fue +0,034 s, de −0,006 a +0,076 s. Se remuestrearon 10.000 veces las manos completas, preservando cada grupo de duración. Estos intervalos describen predicciones existentes y no incorporan nuevos entrenamientos.

## 2. Por qué ordenar bien los pares puede engañar

| Comparación del detector | MP4 | Fusión 2 Hz | Captura 4 Hz |
|---|---:|---:|---:|
| Recuperación con mayor puntaje que su control | 90 | 97 | 100 |
| Empates | 1 | 0 | 0 |
| Inversiones | 9 | 3 | 0 |
| AUC entre manos distintas | 0,624 | 0,653 | 0,661 |
| AUC usando solo el negativo del contraste medio tardío | 0,573 | 0,589 | 0,591 |

La AUC aquí mide la fracción de veces que una recuperación supera al control de otra mano del mismo bloque de examen. Cada empate aporta medio punto. A 4 Hz, el valor de 0,661 significa que el orden fue favorable en aproximadamente dos tercios de esas comparaciones. Una aplicación que recibe una película carece de la referencia exacta de cómo habría evolucionado esa mano si la recuperación se hubiera detenido.

En una exploración posterior se descompuso la variación del puntaje dentro de cada bloque entre el punto medio de las dos ramas y sus desviaciones respecto de él. El componente común al par representó el 91,9 %, 90,3 % y 90,1 % de la variación total, respectivamente. La dispersión entre pares domina a la diferencia que se intenta detectar. Este cálculo no permite separar las contribuciones de luz, anatomía, movimiento y cinética.

El reloj también agrupó los tiempos cerca del centro. La desviación estándar de las duraciones simuladas fue 1,004 s, frente a 0,467, 0,451 y 0,432 s en las predicciones. Estas comprobaciones posteriores no modificaron las reglas.

## 3. Regla ciega de una sola película

Se acepta cuando el puntaje supera estrictamente el máximo de las 20 detenciones de calibración. Si el tiempo estimado es menor de 8 s se emite la cifra. Si alcanza 8 s se emite la categoría prolongada. La respuesta útil requiere un acierto estricto para las cifras y una categoría correcta para las recuperaciones prolongadas. Cualquier respuesta en una detención es una falsa alarma.

| Resultado | MP4 | Fusión 2 Hz | Captura 4 Hz |
|---|---:|---:|---:|
| Recuperaciones aceptadas de 100 | 11 | 15 | 14 |
| Cifras emitidas | 8 | 10 | 9 |
| Cifras en recuperaciones de 6 a menos de 8 s, de 50 | 5 | 6 | 5 |
| Cifras acertadas | 1 | 2 | 2 |
| Error medio entre las cifras emitidas | 0,827 s | 0,835 s | 0,864 s |
| Prolongaciones correctamente identificadas de 50 | 1 | 3 | 3 |
| Subestimaciones de categoría | 3 | 4 | 4 |
| Sobreestimaciones de categoría | 2 | 2 | 2 |
| Respuestas útiles de 100 recuperaciones | 2 | 5 | 5 |
| Pares con respuesta útil y abstención en su control | 1 | 3 | 3 |
| Falsas alarmas en 100 controles | 4 | 8 | 8 |
| Alertas nuevas frente al MP4 | — | 5 | 5 |
| Alertas eliminadas frente al MP4 | — | 1 | 1 |

Ninguna variante cumple la condición de mejorar sin añadir falsas alarmas. Al considerar únicamente las cuatro cifras comunes al MP4 y a 4 Hz, el error bajó de 0,938 a 0,781 s. Es un subconjunto pequeño y seleccionado por ambos detectores. Su tendencia contradice la del análisis principal sobre las 100 recuperaciones.

## 4. Sensibilidad a las particiones

Se repitió la separación de las mismas manos con otras 19 semillas prefijadas. Se presentan las medianas y los rangos de los 20 recorridos, sin escoger el más favorable.

| Indicador | MP4 | Fusión 2 Hz | Captura 4 Hz |
|---|---:|---:|---:|
| Error forzado en segundos | 0,833 (0,781–0,908) | 0,869 (0,794–0,934) | 0,878 (0,801–0,942) |
| AUC entre manos | 0,620 (0,607–0,636) | 0,660 (0,644–0,681) | 0,670 (0,653–0,689) |
| Cifras acertadas | 1 (0–3) | 1 (0–4) | 1 (0–4) |
| Falsas alarmas | 4,5 (2–8) | 5 (2–8) | 5 (2–10) |

En las 20 separaciones ambas variantes con señal previa al códec aumentaron la AUC entre manos y empeoraron el error forzado respecto del MP4 de su misma partición. Las alarmas variaron más. La cantidad de controles de calibración es pequeña y usar su máximo no garantiza cero falsas alarmas fuera de muestra. Los 20 recorridos comparten las mismas 100 manos.

El siguiente contraste útil sería medir, dentro de una toma, una referencia de luz que comparta las perturbaciones del parche y comprobar su aporte al reloj en manos diferentes. La mejor conservación de un canal óptico no demuestra por sí sola que el T90 individual sea identificable. Este resultado afecta a un lector experimental y una familia de simulaciones. No evalúa el rendimiento clínico ni el lector completo de 394.

## Reproducción

Se requieren Python 3.12, NumPy, color391.py y Perfiles391.json en la misma carpeta. Se comprueban las huellas del protocolo y de los perfiles. El cálculo se limita a un hilo y no requiere acelerador ni conexión. Para recalcular en una copia del paquete se puede ejecutar

```bash
python3 -B reloj394b.py
python3 -B pruebas394b.py
```

En Reloj394b.json cada par contiene los puntajes y tiempos predichos en el orden recuperación y detención. Los tiempos predichos en controles no corresponden a un cruce real. La clave score reúne las métricas, delta las diferencias frente al MP4, rows las predicciones y límites, sensitivity los recorridos y posthoc los diagnósticos posteriores.
