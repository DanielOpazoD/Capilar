# Capilar 258 · ¿Cuánto se mueve el reloj al mover el dedo?

El experimento compara cuatro alternativas en desarrollo sintético, con dos inicializaciones por alternativa. El modelo recibe un perfil de 38 ventanas por 92 variables. El análisis es retrospectivo. No estima fuerza, circulación sanguínea absoluta ni el instante en que una persona dejaría de contar.

## Hipótesis y factores

1. Comparar dos vistas de un mismo perfil, antes y después de un desplazamiento del atlas, podría reducir el cambio de fecha sin borrar diferencias reales entre dos recuperaciones.
2. Aprender la fiabilidad de cada zona por separado en el núcleo y en la periferia podría disminuir el efecto de perder identidad espacial.
3. Una red puede parecer estable si ignora lo que cambia. La sensibilidad al T90 y a las detenciones se estudia por separado.

| Familia | Consistencia explícita | Atención regional adicional | Redes |
|---|---|---|---|
| 0 | Ausente | Ausente | 0 y 1 |
| 1 | Presente | Ausente | 2 y 3 |
| 2 | Ausente | Presente | 4 y 5 |
| 3 | Presente | Presente | 6 y 7 |

Las cuatro familias usan el mismo tronco de contraste relativo aprendido por zona y recurrencia bidireccional. Cada paso de entrenamiento muestrea 24 pares de cruce y control y 48 perfiles libres. Sobre los primeros 12 pares se construyen 24 vistas adicionales mediante traslación, giro y deformación de las coordenadas de 13 zonas. El desplazamiento varía con el tiempo. Se interpolan señal, calidad y gradientes. Cada pareja comparte el desplazamiento. Las referencias externas y el eje temporal se conservan. La duplicación garantiza que la mano, la curva y su tiempo real permanecen idénticos antes y después de la intervención. La operación aproxima un error de seguimiento. No reproduce desoclusiones ni inventa texturas fuera del atlas.

El control de entrenamiento recibe también estas vistas y las mismas pérdidas supervisadas. Todas las redes aprenden el orden de la probabilidad de cruce en los pares desplazados. El factor de consistencia añade concordancia de probabilidades de cruce y detención, de la distribución temporal acumulada y del tiempo esperado. Los términos temporales se aplican solo a cruces conocidos. Durante el entrenamiento hay máscaras aleatorias distintas en las dos vistas, por lo que la concordancia incluye el efecto de esa regularización. La rama regional aprende un peso por zona a partir de calidad, gradiente y discrepancias de nivel y cambio cromático dentro del grupo. La zona central y las cuatro vecinas se agrupan por separado de las ocho periféricas.

## Datos fijados

Solo intervienen los perfiles sintéticos de 125, 131 y 137 para entrenamiento y 143 para seleccionar el paso de menor pérdida. El [manifiesto](matrices.json) documenta las cuatro matrices. [preparar258.py](preparar258.py) permite cotejar cada bloque contra los campos originales, comprobar que las manos son disjuntas y reproducir el archivo enviado. Se excluyen las filas adicionales de campañas posteriores del contenedor histórico. El código de inferencia carece de acceso a etiquetas o a la identidad de los pares.

## Contrastes sobre 143

El [evaluador](estres.py) utiliza los grupos de [Manos.json](Manos.json) reconstruidos por [manos258.py](manos258.py). Los 1.915 perfiles participan también en la selección de pesos. Esta evaluación sirve para interpretar el mecanismo y resulta optimista como estimación del rendimiento en manos nuevas.

- En 96 manos con T90 entre 6 y 8 segundos, cada una aporta cuatro recuperaciones y cuatro controles correspondientes a las mismas condiciones de luz y movimiento. El contraste principal es el cambio absoluto de fecha al activar el movimiento, promediando ambas condiciones de luz en cada mano. Se comprueba la igualdad de la curva de déficit de referencia. También se informa el signo del cambio, el error frente al T90, los aciertos con error absoluto inferior a 0,5 s y los controles que atraviesan el umbral bruto de probabilidad de cruce mayor de 0,90.
- En otras 95 manos con dos T90 diferentes, cada uno con y sin rebote, se mide la capacidad de conservar su orden y la fracción de la diferencia temporal recuperada. El cambio entre formas con T90 igual se informa por separado.
- Se mezclan las zonas centrales, la periferia y las dos referencias de cada par con y sin movimiento. Para atribuir el cambio a cada bloque se promedian sus contribuciones marginales en los seis órdenes de sustitución de Shapley. La suma algebraica reconstruye la diferencia de la red. Las mezclas pueden carecer de equivalente físico. El efecto atribuido a una región depende del modelo.
- Los contrastes entre brazos usan 4.096 remuestreos de manos completas, semilla 258055, e intervalos percentiles del 95 %. Los tres números de cada contraste son la media de las diferencias, el percentil 2,5 y el 97,5. No incluyen la variación entre entrenamientos. Las dos semillas se promedian como distribuciones antes de calcular el tiempo condicionado al cruce.

La fecha condicional se examina incluso en eventos a los que la red atribuye baja probabilidad. Esta lectura permite descubrir fallos del reloj, pero el producto debe decidir por separado cuándo emitir una medición. Los conteos a 0,90 describen la probabilidad bruta del clasificador. Ese umbral de investigación es distinto del 90 % de recuperación que define el T90. La admisión final y los falsos positivos de la aplicación se verifican con el lector completo.
