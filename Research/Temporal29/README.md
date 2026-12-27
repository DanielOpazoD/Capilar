# Capilar 29 · ¿Por qué se adelantaba el T90 lento?

Capilar 29 es un estimador de investigación. El T90 comienza cuando el operador empieza a retirar el dedo y termina cuando el pulpejo alcanza el 90 % de recuperación. El simulador conoce el instante de retirada y la curva de recuperación. El estimador tiene que inferirlos a partir de cada video. Se conserva la admisión de 28D y el criterio de acierto, un error absoluto **estrictamente inferior a 0,50 s**.

**Resultado principal.** En el tramo previsto de 6 a menos de 7,55 s del examen Lentos, el nuevo estimador acertó 175 veces frente a 136 de 28D, con 345 lecturas de las mismas 480 señales. Ganó 73 aciertos y perdió 34. Sobre todas las señales la mejora fue de 8,13 puntos porcentuales (IC del 95 % de 4,17 a 12,08). Entre las lecturas, el error absoluto medio bajó de 0,793 a 0,697 s, con una diferencia de −0,096 s (IC de −0,147 a −0,044).

La mejora se limita a simulaciones. Sigue habiendo adelantos grandes, menor rendimiento en parte de los tiempos intermedios y falsos positivos ante cambios de iluminación. Por eso el estimador permanece en el laboratorio. Las aplicaciones de Mac y iPhone conservan su motor.

## Qué falló en la ronda 28

Se revisaron 4.462 lecturas de 6.648 señales en los siete exámenes anteriores. De las 1.136 lecturas con T90 de al menos 6 s, la versión 27 acertó 469 y 28D acertó 443. El sesgo medio pasó de −0,518 a −0,746 s. El error absoluto medio subió de 0,859 a 0,916 s. Los mismos videos permiten localizar la diferencia.

* 28D dio tiempos más cortos en 868 de 1.136 casos. Rescató 82 aciertos y perdió 108. En 103 de esas pérdidas se adelantó y en cinco se atrasó. Las curvas de dos fases y las de forma 0,85 perdieron 19 aciertos netos cada una. Las de forma 1,65 ganaron diez.
* La retirada se detectó con un error absoluto medio de 0,041 s. Todas esas lecturas tenían al menos 14,85 s de seguimiento. El tratamiento final de los destellos desplazó el tiempo medio apenas +0,005 s respecto a 28C. Estos cambios son pequeños en comparación con el desplazamiento de −0,228 s desde 27.
* Los lectores temporales tendían a acercar las duraciones al centro. 28D sobrestimaba los T90 inferiores a 3 s en 0,900 s y subestimaba los de al menos 7 s en 1,021 s. En la rama conjunta que integra la probabilidad de seguir antes del T90, el área que faltaba antes del tiempo real creció de 0,914 a 1,263 s y el exceso posterior bajó de 0,402 a 0,325 s.
* El espaciado del reloj antiguo por sí solo explica poco. Al integrar 841 curvas objetivo ideales, el error máximo entre 6 y 7,55 s fue 0,0037 s redondeado hacia arriba. La señal estimada por las redes caía demasiado pronto. Las simulaciones originales tampoco separaban bien un T90 muy lento de un cambio de velocidad de toda la escena.

El [diagnóstico por rama, forma y origen](datos/diagnostico.json) y el [análisis de la integral](datos/reloj.json) son retrospectivos. La reserva 2.1.5 quedó fuera de esta ronda.

## Qué cambió

1. El [generador](banco29.py) cambia el T90 hasta 9,2 s manteniendo constantes la anatomía, la trayectoria, la cámara y el reloj del reflejo. El ruido del sensor es independiente entre videos. En el [control inverso](inverso29.py) se modifica la rapidez del entorno y se mantiene el T90, que puede llegar a 10 s.
2. Se entrenaron [lectores sobre la misma señal](aprender29.py) con 6.399 recuperaciones de 1.628 escenas de desarrollo. Incluyen un control sin pérdida por pares, redes que aprenden la diferencia temporal entre variantes de una escena y dos redes que estiman una distribución del T90 sobre 96 tiempos de 0,20 a 11,60 s. Una [rama de dos frecuencias](doble29.py) conserva 16 Hz al comienzo y promedia a 4 Hz hasta aproximadamente 12,5 s. Se comparó además un [ajuste a ocho familias de curvas](cola29.py).
3. Se compararon ocho combinaciones mediante validación cruzada de seis particiones por escena en 750 lecturas de 110 familias. El [criterio](calibrar29.py) pondera en 45 % los tiempos inferiores a 6 s, 35 % los de 6 a menos de 7,55 s y 20 % el resto. La combinación elegida pasó de 311 a 378 aciertos en desarrollo. Esta evaluación sirvió para seleccionar el modelo.
4. La [mezcla seleccionada](datos/modelo29.json) da cerca de un 57 % del peso a la media y mediana de las dos distribuciones lineales y un 9 % al lector de dos frecuencias. El ajuste explícito a plantillas no recibió peso apreciable en la cifra. Si la referencia de la falange sale del encuadre, la mezcla recurre al lector del pulpejo. Las cámaras, los grupos y el T90 de referencia quedan fuera de la inferencia.
5. Se fijaron los pesos, la regla de lectura y la escala del intervalo en el commit `0c3ae0c` antes de comparar con las etiquetas de examen. El [plan](Plan.md) distingue el resultado principal de las comprobaciones añadidas después. El [manifiesto](congelado29.sha256) identifica los pesos y la calibración.

## Cuatro exámenes nuevos

Los 6.060 videos de examen proceden de 684 escenas distintas de las de desarrollo. Los recuentos de aciertos incluyen en el denominador todas las señales, incluso las rechazadas. El error absoluto medio y el sesgo se calculan en segundos sobre las lecturas. Un falso positivo es cualquier tiempo emitido en un control sin relleno. Se comprobó la igualdad de admisión por archivo, incluidos los vetos alternativos.

| Banco | Lecturas / señales | Aciertos 28D → 29 | Error medio 28D → 29 | Falsos positivos en ambos |
|---|---:|---:|---:|---:|
| Lentos | 1.315 / 1.920 | 522 → 622 | 0,994 → 0,828 | 47 / 480 |
| Otras cámaras y formas | 625 / 1.152 | 173 → 190 | 1,457 → 1,326 | 14 / 288 |
| Distribución habitual | 463 / 720 | 295 → 287 | 0,525 → 0,541 | 0 / 540 |
| Entorno a distintas velocidades | 496 / 720 | 139 → 169 | 1,317 → 1,209 | 34 / 240 |
| **Total** | **2.899 / 4.512** | **1.129 → 1.268** | **1,074 → 0,955** | **95 / 1.548** |

| T90 de referencia | Señales | Leídas | Aciertos 28D → 29 | Error medio 28D → 29 |
|---|---:|---:|---:|---:|
| Menos de 3 s | 1.047 | 561 | 327 → 332 | 0,968 → 0,801 |
| 3 a menos de 4 s | 444 | 290 | 153 → 147 | 0,829 → 0,791 |
| 4 a menos de 5 s | 433 | 291 | 132 → 130 | 0,750 → 0,782 |
| 5 a menos de 6 s | 407 | 271 | 126 → 116 | 0,735 → 0,766 |
| 6 a menos de 7,55 s | 1.170 | 792 | 312 → 356 | 0,906 → 0,849 |
| 7,55 s o más | 1.011 | 694 | 79 → 187 | 1,723 → 1,415 |
| **Desde 6 s** | **2.181** | **1.486** | **391 → 543** | **1,288 → 1,113** |

En los lentos, 29 acertó en el 24,9 % de las señales y el 36,5 % de las lecturas. Ganó 268 aciertos y perdió 116. La mejora sobre señales fue de 6,97 puntos porcentuales (IC del 95 % de 5,15 a 8,84). La diferencia de error fue −0,175 s (IC de −0,206 a −0,142). El adelanto medio disminuyó de 1,138 a 0,866 s. El percentil 90 del error absoluto siguió en 2,566 s. Por debajo de 6 s perdió 13 aciertos netos (−0,56 puntos, IC de −2,06 a +0,94), aunque el error medio bajó de 0,850 a 0,788 s. Los intervalos de las diferencias se calcularon con 10.000 remuestreos de escenas enteras dentro de cada banco. Los subgrupos adicionales son descriptivos.

**Corrección lineal de referencia.** Ajustar únicamente 1,11957 × T90 de 28D − 0,36325 s logró 523 aciertos lentos y un error medio de 1,093 s. La ventaja de 29 en aciertos frente a esta referencia fue de 0,92 puntos (IC de −0,64 a +2,43), con 0,020 s más de error medio. En el conjunto de todas las duraciones, la corrección lineal logró 1.203 aciertos y un error de 1,025 s frente a 1.268 y 0,955 s de 29. Buena parte de la ganancia lenta se puede conseguir recalibrando.

**Controles y errores de clasificación.** Se conservaron los 95 falsos positivos (6,14 %). Entre estos, 40 tiempos de 28D y 41 de 29 alcanzaron 6 s. Por separado, entre las 1.413 lecturas de rellenos más cortos, 28D situó 156 en 6 s o más y 29 situó 154. Entre las 1.486 lentas, 28D reconoció 1.026 como tales y 29 reconoció 1.115. Los seis segundos son una división del experimento. El filtro estricto ya existente retuvo 2.532 lecturas, con 1.143 aciertos y 29 falsos positivos en 1.548 controles. Se muestra como análisis alternativo.

**Incertidumbre.** Se reservaron 84 escenas para calibrar los intervalos después de fijar el predictor. En 67 hubo lecturas, de las que se eligió una al azar por escena con semilla fija. Se usó el error absoluto dividido por una escala de dispersión entre lectores y velocidades, con rango 62 para el objetivo nominal del 90 %. Los intervalos incluyeron 2.659 de 2.899 referencias (91,7 %) y su ancho mediano fue 4,24 s. En Cámaras la inclusión bajó a 517 de 625 (82,7 %). Son intervalos experimentales amplios, sin garantía para otro teléfono o persona.

## ¿El modelo utiliza el final de la recuperación?

Una pendiente de 1 significa que, si el tiempo real aumenta un segundo, la estimación aumenta en promedio un segundo. Una pendiente cercana a 0 indica poca respuesta al cambio. El cálculo usa diferencias emparejadas dentro de la misma escena. Cada contraste se limita a pares o grupos completos y conserva las grabaciones rechazadas en los recuentos de cobertura.

* En 320 pares lentos del examen Lentos, la pendiente subió de 0,458 a 0,561. En el examen inverso, con el mismo T90 y el foco y movimiento a velocidades diferentes, la diferencia absoluta media de 220 pares bajó de 1,021 a 1,001 s. El contexto todavía altera la lectura.
* En el [ensayo de dos fases](datos/dosfases.json) se variaron la fracción rápida y ambas tasas. En el tramo lento se emitieron 336 tiempos de 480 señales. Los aciertos subieron de 44 a 54 y el error bajó de 1,715 a 1,523 s. La ganancia de aciertos fue incierta (IC del 95 % de −0,42 a +4,79 puntos). La corrección lineal llegó a 54 aciertos y 1,459 s. Desde 7,55 s ambas versiones acertaron solo ocho veces en 240 señales.
* En el [ensayo de inicio común](datos/iniciocomun.json), 93 de 144 escenas tuvieron las cuatro lecturas. Al cambiar toda la curva, la pendiente pasó de 0,484 a 0,615. Cuando los primeros 3 s de recuperación eran iguales y solo cambiaba el final, pasó de 0,013 a 0,125. El descenso entre las dos condiciones en 29 fue de 0,490 (IC del 95 % de 0,380 a 0,596). En 87 de esos cuartetos la falange estaba visible en todas las variantes. Su pendiente con inicio común fue 0,124. Los otros seis cuartetos tienen la referencia recortada y se dejaron sin estimación de subgrupo.
* En la [prueba de cámara fija](datos/sensor.json) se comprobó la igualdad de los fotogramas decodificados hasta los primeros 3 s en los 288 tríos de 6, 7,5 y 9 s. La curva se modificó después de ese punto, con una transición continua y creciente del tiempo. Los tres videos de cada condición compartieron deliberadamente el ruido para aislar el efecto temporal. Se conservaron la cuantificación, la resolución y la conversión YUV 4:2:0. Con luz fija y sin ruido agregado, la pendiente pasó de 0,136 a 0,255. Los 3 s reales entre extremos produjeron solo 0,76 s de separación en 29. Con ruido agregado la separación fue 0,73 s.
* La deriva global de luz simulada dejó las 288 recuperaciones de esa condición sin lectura. El motor antiguo se abstuvo en todas y el filtro de contraste necesario para rescatarlas obtuvo a lo sumo 0,234 frente a su umbral congelado de 0,922. Las 288 superaban la prueba de amplitud. Esto impide comparar conjuntamente las seis condiciones previstas. En un análisis exploratorio de las 47 escenas completas con luz fija y deriva local, la deriva local redujo la pendiente en 0,105 sin ruido y en 0,097 con ruido. El efecto de añadir ruido fue de −0,011 con luz fija y −0,004 con deriva local, con intervalos que incluyen cero.

| Pruebas suplementarias, fuera del total principal | Lecturas / señales | Aciertos 28D → 29 | Error medio 28D → 29 | Falsos positivos en ambos |
|---|---:|---:|---:|---:|
| Dos fases variables | 500 / 720 | 111 → 127 | 1,454 → 1,285 | 21 / 240 |
| Inicio común y libre | 402 / 576 | 105 → 141 | 1,229 → 1,041 | 19 / 288 |
| Cámara fija | 575 / 864 | 240 → 244 | 1,064 → 1,044 | 0 / 288 |

En otro [control de señales](datos/gemelos.json) se construyeron 512 pares por condición de matrices de log(G/R) con 25 parches del pulpejo y 18 testigos. Un gemelo recuperaba color y en el otro se detenía la recuperación a los 3 s. Una deriva añadida igualaba la media del pulpejo en cada instante. Por construcción esa media sola daba un área bajo la curva ROC de 0,50. Comparar pulpejo y falange alcanzó 0,929 con deriva global y 0,50 con deriva restringida al pulpejo. Relacionar la pendiente tardía de cada parche con su cambio temprano dio 0,773 y 0,570. Una deriva que imita exactamente el patrón espacial de la recuperación dejó todos los métodos en 0,50. Es un control de identificabilidad en señales construidas, ajeno al recuento de MP4.

**Interpretación.** El reloj de 29 aprovecha algo más de información tardía, pero depende demasiado del inicio incluso al fijar la iluminación y retirar el ruido simulado. Una deriva local agrava el problema. Queda por separar el efecto del entrenamiento, la transformación espacial del color y la resolución del sensor. El siguiente cambio que probaría es entrenar con tríos de inicio idéntico y exigir que el lector ordene la fase tardía. El examen de ese cambio deberá utilizar escenas nuevas.

Se realizaron tres revisiones de código y resultados sintéticos con Claude Fable 5.2 solicitando esfuerzo máximo. Sus observaciones motivaron el control inverso, la rama de dos frecuencias, la variación de las tasas de dos fases y los controles de inicio idéntico y ruido compartido. El modelo y las decisiones de admisión se mantuvieron fijos en estas comprobaciones.

## Reproducción local

Esta ronda generó 13.356 MP4 simulados. Se destinaron 4.320 al entrenamiento, selección y calibración, 6.060 a los exámenes y 2.976 a las tres pruebas suplementarias. Todos los recuentos corresponden a simulaciones. Las escenas son las unidades de remuestreo y las variantes de una escena están relacionadas.

El entorno de investigación requiere Python 3.12, PyTorch, NumPy, SciPy, scikit-learn, joblib, OpenCV, FFmpeg con libx264 y Node. Se necesitan las dependencias locales, modelos y bancos de las rondas 24 a [28](../Adaptacion28/README.md). Los pesos binarios y videos se conservan fuera del repositorio. Los resultados agregados, el código y las huellas quedan en Git.

Desde esta carpeta, con el entorno de investigación activado, los siguientes comandos permiten analizar una grabación, verificar la ronda local o reconstruirla en una carpeta nueva.

```bash
python3 analizar29.py /ruta/video.mov /ruta/nueva-medicion.json
./verificar.sh ../../build/r29 ../../build/r29/salidas
./reproducir.sh ../../build/r29-replica
```

El [analizador](analizar29.py) admite hasta 40 s de grabación y exige al menos 10 s de seguimiento tras la retirada. El [verificador](verificar.sh) comprueba las huellas y la replicación de las métricas. Se ejecutaron 18 pruebas automáticas, 400 comparaciones de tiempos, filtros e intervalos al procesar 50 MP4 directamente y 72 combinaciones de filtros del visor sin conexión. La reproducción completa vuelve a generar y entrenar. Las diferencias de plataforma pueden cambiar los pesos.

El visor Capilar.html permite comparar bancos y duraciones, además de reproducir 592 videos de 72 escenas. Los archivos Mediciones.csv, DosFases.csv, InicioComun.csv y Sensor.csv contienen los 9.036 videos evaluados. La [auditoría de los CSV](datos/auditoria.json) reproduce los recuentos y separa las lecturas en controles de los errores al distinguir duraciones. También se pueden consultar los [resultados completos](datos/resultados.json) y la [selección en desarrollo](datos/desarrollo.json).
