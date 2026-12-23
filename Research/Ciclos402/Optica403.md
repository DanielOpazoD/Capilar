# Capilar 403 · ¿Continúa la recuperación tras el cruce estimado?

En los dos bancos históricos estudiados, una reducción adicional del contraste después del cruce estimado fue más frecuente en las recuperaciones que en los controles. **La señal adicional sigue siendo ambigua.** Por ejemplo, en el banco de 400 el contraste descendió en 115 de 145 recuperaciones y también en 83 de sus 145 controles. Exigir solo una pendiente positiva aceptaría muchas detenciones.

[Protocolo de exploración](Protocolo403.md) · [Resultados](Estudio403.json) · [Extractor](optica403.py) · [Análisis](estudio403.py)

## Cómo se interpreta la comparación

Cada pareja contiene una recuperación y una detención con la misma mano, cinética inicial, movimiento, luz y compresión. Se calcula el tiempo candidato en cada archivo por separado mediante la mediana neuronal histórica, condicionada a que exista un cruce. El tiempo del simulador se usa para seleccionar las parejas de 7 a 8,5 s. Se compara el avance observado en las dos películas. El porcentaje mide con qué frecuencia el indicador asignó mayor avance a la recuperación, otorgando medio punto a cada empate. Todos los resultados corresponden a simulaciones de desarrollo.

| Banco y cinética | Parejas con apoyo en ambas / posibles | Avance previo | Avance posterior e intervalo del 95 % | Voto regional posterior | Probabilidad histórica de cruce |
|---|---:|---:|---:|---:|---:|
| 394, todas | 148/192 | 60,8 % | 70,3 % [61 a 81] | 72,6 % | 91,6 % |
| 394, dos velocidades | 75/96 | 63,3 % | 78,0 % [66 a 89] | 76,7 % | 94,0 % |
| 400, todas | 145/176 | 57,2 % | 75,9 % [69 a 82] | 80,3 % | 90,7 % |
| 400, dos velocidades | 73/88 | 52,1 % | 77,4 % [67 a 88] | 80,8 % | 89,0 % |

De las 12 manos del tramo en 394, diez aportaron referencia utilizable en alguna pareja. En 400 contribuyeron 19 de 22 manos. Los intervalos usan 10.000 remuestreos por mano dentro de cada serie. La pendiente posterior también distinguió el 74,0 % y el 75,7 % de las parejas utilizables al fijar el tiempo candidato en 8 s. Si se proporciona el T90 real solo para el análisis, las fracciones son 76,7 % y 74,7 %. La huella centrada sin referencia exterior distinguió apenas el 51,2 % y el 51,6 % de las parejas con seguimiento pero sin apoyo externo en ambos archivos.

Estos resultados evalúan la ordenación dentro de parejas. Una red que recibe una película aislada debe decidir también si ocurrió la recuperación y estimar cuándo. El mejor indicador aislado de la tabla sigue siendo la probabilidad neuronal histórica. Para comprobar el aporte adicional de estos canales se requiere comparar los modelos en manos nuevas.

## Entradas por ventana

Se usan 38 ventanas de 0,50 a 9,75 s. El estimador revisa hasta seis puntos, separados 0,25 s, a cada lado de la ventana candidata y comparte el punto del centro. El avance es el negativo de la pendiente de contraste, en unidades de contraste normalizado por segundo. El denominador es la mediana regional del contraste inicial, con un mínimo de cuatro veces el ruido o 2,4 unidades. La componente cromática combina 74 % de verde y 26 % de azul relativos al rojo. Se limita cada canal al intervalo de −3 a 3.

| Índice | Medida |
|---|---|
| 0 | Menor apoyo del testigo exterior entre la ventana previa y la posterior |
| 1, 2 | Medianas regionales de avance previo y posterior |
| 3, 4 | Cambio del avance y desviación absoluta mediana del avance posterior |
| 5 | Media de los avances posteriores por zona, acotados con tangente hiperbólica tras dividir por dos veces el ruido |
| 6, 7 | Avance posterior de cinco regiones centrales y ocho exteriores |
| 8, 9 | Avance de la proyección de la huella espacial centrada en el contraste inicial, antes y después |
| 10, 11 | Evolución del contraste centro–borde y magnitud del cambio transversal al eje cromático supuesto |

La [referencia de 392](../Ciclos390/Referencia392.md) estima 13 ganancias a partir de un resumen exterior común. Cada ajuste lineal ponderado exige masa de confianza de 1,5 y suma ponderada de cuadrados centrados de los tiempos de al menos 0,12. Si falla cualquiera de los dos ajustes se anulan los canales 0 a 7. Los cuatro últimos se calculan aparte. El centrado espacial cancela traslaciones aditivas comunes posteriores a la referencia inicial. El componente transversal usa la hipótesis azul = 1,25 × verde. Puede variar con el tejido o con la cámara.

La independencia de la referencia es limitada. La falange interviene en su confianza y el factor de escala depende del pulpejo. El estimador usa las mismas regiones que el seguimiento anterior. Una pérdida de identidad del tejido o una variación local de luz pueden simular avance. El cálculo es retrospectivo y la confianza externa de 392 puede depender de una ventana adyacente.

## Reproducción

Desde Research/Ciclos402 con el entorno del proyecto completo, ejecutar `source ./entorno.sh`, `"$P" -B pruebas403.py` y `"$P" -B estudio403.py`. Las diez pruebas del extractor necesitan NumPy y los módulos de referencia de 392. El análisis necesita además los perfiles históricos y los CSV de los bancos 394 y 400.
