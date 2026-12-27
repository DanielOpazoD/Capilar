# Capilar 282 · Nivel absoluto y punto medio de la recuperación

## Pregunta

En 276 el contraste por ventana mejoró la diferencia entre curvas de una misma mano, pero el error del punto medio aumentó. Se estudia si la supervisión específica del punto medio o el refuerzo de la precisión absoluta pueden reducir ese error, sostener la separación entre recuperación y detención y conservar la fecha del cruce.

## Datos

Se utilizan únicamente perfiles sintéticos de las campañas 125, 131 y 137 para entrenar. La campaña 143 selecciona el paso de cada red. El protocolo no emplea videos reales, campañas posteriores ni material reservado.

El [constructor](preparar270.py) conserva los perfiles de 38 ventanas por 92 señales. Verifica las claves de las celdas, la igualdad de los perfiles y las identidades de los pares contra las matrices de cada campaña. Recupera el campo `canonical` de la simulación por su clave exacta y comprueba que ninguna mano se comparte entre campañas. Este campo representa el déficit adimensional de recuperación simulado en cada ventana. El 90 % de recuperación corresponde a un déficit de 0,10. Un déficit negativo representa sobrepaso. Las tomas sin curva válida se excluyen de las pérdidas y métricas del déficit. Se mantienen para detectar ausencia de cruce.

| Conjunto | Manos | Tomas | Con curva | Cambiaron de etiqueta frente a 265 | Mayor cambio absoluto por ventana | Manos con ocho vistas |
|---|---:|---:|---:|---:|---:|---:|
| Entrenamiento | 716 | 5.709 | 5.423 | 2.141 | 0,04226 | 286 |
| Selección | 240 | 1.915 | 1.819 | 633 | 0,03833 | 96 |

Cada mano del contraste dispone de una recuperación y un control en cuatro condiciones. Se compara la toma limpia con la de iluminación y movimiento combinados, y la de iluminación aislada con la de movimiento aislado. Se exige identidad de la curva canónica y del desenlace en ambas vistas. Por mano resultan dos pares de cruces y dos de controles. La columna 44 de las etiquetas almacena el índice de la otra vista, o −1 si está ausente. Las etiquetas jamás se pasan al lector.

## Diseño factorial

El control de este experimento es la familia 1 de Capilar 276, que ya aprendía el contraste entre recuperación y control. Se compara además con la familia 0 de 276, el modelo original sin ese contraste. La [referencia congelada](Referencia.json) conserva los resúmenes y las máscaras de eventos, aciertos y controles con probabilidad de cruce por encima de 0,90 en 143. El [script de referencia](referencia.py) los reconstruye desde los pesos anteriores.

| Familia | Refuerzo del punto medio | Refuerzo de cada trayectoria | Redes |
|---|---|---|---|
| 0 · Contraste | Ausente | Ausente | 0 y 1 |
| 1 · Punto medio | Presente | Ausente | 2 y 3 |
| 2 · Individual | Ausente | Presente | 4 y 5 |
| 3 · Ambos | Presente | Presente | 6 y 7 |

El reloj bidireccional aprende la curva, su incertidumbre marginal por ventana y el tiempo de cruce usando la toma completa. Los cuatro brazos comparten las pérdidas de consistencia entre diferentes vistas de la misma mano, separación de la probabilidad de cruce respecto al control y estado óptico. La selección de pasos en 143 suma la puntuación del reloj y 0,14 veces la pérdida marginal logarítmica de la trayectoria.

Se emparejan las semillas de inicialización, perturbaciones y muestreo. Cada paso presenta 24 pares de cruce y control con aumentos compartidos y 48 perfiles libres. Para comparar condiciones ópticas se añaden seis grupos de cuatro perfiles sin aumento, dos vistas del cruce y dos del control. El límite por red es de 3.200 pasos con verificación del tiempo cada 100 pasos. Una diferencia de duración de las ejecuciones puede cambiar la cantidad de pasos o el punto seleccionado.

### Refuerzo de la zona de interés

Un 80–98 % de recuperación equivale a un déficit entre 0,02 y 0,20. Si se diera más peso a las etiquetas dentro de esa banda, la red tendría un incentivo para arrastrar su media hacia ella. Se usa una divergencia de Bregman que amplifica el gradiente cuando la **predicción** cae en el intervalo y mantiene como objetivo la media condicional en el problema escalar.

Sean y el déficit verdadero, p su estimación, c la función que limita un número al intervalo [0,02, 0,20] y u = c(y) − c(p). La pérdida por ventana es

```text
L = ((y − p)² + 3 × (u² + 2u × (y − c(y)))) / (2 × 0,06²)
```

En el interior del intervalo la derivada respecto de p es 4 × (p − y) / 0,06². Fuera del intervalo es (p − y) / 0,06². En los extremos se adopta la convención de derivación de PyTorch. El factor que multiplica el error depende de p, así que el gradiente esperado se anula en la media condicional. Es una propiedad de este término por separado. La red comparte parámetros entre ventanas y objetivos, lo que obliga a comprobar su sesgo empíricamente.

- La familia 1 añade 0,30 veces la media de esta pérdida sobre el punto medio de los 36 pares por paso. Ambas referencias deben ser válidas. Para calcular y y p se promedian por separado los déficits de los dos integrantes y sus estimaciones. El gradiente de esta pérdida es igual en ambos integrantes.
- La familia 2 añade 0,22 veces la media de la pérdida por trayectoria válida, incluyendo las no emparejadas. El modelo sigue recibiendo una sola toma en cada predicción.
- La familia 3 suma ambos términos con los mismos pesos. La comparación incluye el efecto de aumentar la penalización total. No distingue por sí sola si una mejora depende de la forma de la penalización o de su escala.
- El contraste, la escala de incertidumbre, los marcadores y la regla de selección se mantienen en todas las familias.

### Contraste por ventana

La supervisión usa 36 pares por lote. Para cada uno, la brecha deseada es el déficit canónico del control menos el de la recuperación. La red predice ambas curvas por separado. Solo la función de coste puede compararlas.

- Cuando ambas referencias coinciden con tolerancia 0,00001, el objetivo es brecha cero con peso 0,22.
- Si la referencia ya diverge pero ambos perfiles siguen siendo idénticos desde el inicio, se omite el contraste en esa ventana.
- Se aprende la brecha verdadera cuando el déficit difiere y se observa al menos una diferencia en los perfiles hasta esa ventana. La diferencia puede ser ruido. La condición no demuestra que sea físicamente posible reconocer la divergencia.
- La pérdida de Huber suavizada se aplica a la brecha, en unidades de 0,06 y con peso global 0,34. Una ventana activa con déficit de control en (0,10, 0,12] recibe peso relativo 1,6. Se penaliza con peso 0,08 el cambio del error a medio segundo, en unidades de 0,04, únicamente cuando ambas ventanas están activas. Se exige referencia canónica en las dos tomas.

### Marcadores temporales

Cada red entrena una rama separada con una GRU unidireccional. Sus entradas por ventana son las dos referencias y trece zonas relativas a la luz media de ambas referencias, más los gradientes. Esta rama no centra el perfil por la media de la toma. Predice tres objetivos con entropía cruzada binaria de peso global 0,75.

1. El T90 ya ocurrió al llegar a la ventana t.
2. El T90 ocurrió en el intervalo (t − 1 s, t].
3. Todavía no hay cruce, el déficit actual está en (0,10, 0,22], las últimas cinco ventanas tienen todas déficit superior a 0,10 y su rango no supera 0,012. Es una señal de poca variación local. También puede producirse en recuperaciones lentas y pausas transitorias. El objetivo vale cero sin referencia válida y la evaluación de este marcador se limita a perfiles con referencia.

Los marcadores no alimentan al reloj. Las distintas familias emparejadas por semilla pueden compartir marcadores si seleccionan el mismo paso. Contarlos como votos independientes exageraría la evidencia. Tampoco se impone monotonicidad ni calibración a estas salidas.

El [lector](../inferir282.py) conserva la interfaz de 276 en `juntos(x)`. La función `completa(x)` añade los marcadores como cuarto resultado con forma [N, 4, 38, 3]. Los centros de ventana van de 0,50 s a 9,75 s en pasos de 0,25 s. Solo la rama de marcadores está restringida al prefijo del perfil ya construido. El seguimiento y segmentación previos pueden depender de la secuencia completa. El reloj principal también accede a ventanas posteriores.

La salida combina dos semillas por familia. La varianza total es la media de las varianzas marginales más la varianza entre las dos medias. La probabilidad por ventana se promedia entre las dos distribuciones normales. Expresa el estado a ese tiempo particular, mientras que el T90 es la fecha del primer cruce. Un rebote o una detención pueden separar ambas magnitudes. Las 38 ventanas se observan completas en la inferencia y este experimento no valida pronóstico en tiempo real.

## Riesgo compartido entre vistas

Una cabeza adicional aprende tres desenlaces de error del propio modelo, medidos sin máscaras aleatorias en pares de entrenamiento. Se separa su gradiente del extractor. El lector recibe una toma aislada. La otra vista se usa solo para generar la etiqueta y evaluar.

1. En un cruce verdadero, los dos errores de fecha superan 0,5 s en la misma dirección.
2. Ambas vistas clasifican mal la presencia o ausencia de cruce al umbral de probabilidad mayor de 0,50.
3. Los errores medios de déficit en las últimas cinco ventanas superan 0,02 en la misma dirección.

La supervisión del riesgo se genera durante el aprendizaje y no usa predicciones fuera de muestra. Se puntúa la predicción final frente a los errores del conjunto de dos semillas. La calibración puede cambiar por la transición desde una sola red al conjunto y por la selección de los pasos. Los pares de riesgo contienen únicamente cruces entre 6 y menos de 8 s y sus controles. La extrapolación de estos riesgos a otras duraciones requiere pruebas aparte.

## Evaluación interna en 143

- Sobre las 1.915 tomas se calculan el error de fecha en cruces reales, el Brier para cruce y detención y los cambios por identidad frente a la familia 0. Para esta comparación una probabilidad bruta de cruce mayor de 0,90 es alta. Un acierto alto exige además error absoluto menor de 0,5 s.
- En las 1.819 curvas válidas se evalúan el error absoluto, el Brier del estado óptico y la cobertura del intervalo formado por la media más o menos 1,28155 desviaciones totales. La cobertura de referencia es del 80 % bajo una aproximación normal. Se estudian por separado las ventanas de déficit verdadero entre 0,08 y 0,12.
- En las 96 manos completas se calculan cambios de fecha al introducir movimiento sin cambiar la iluminación, diferencias del déficit entre vistas y riesgo compartido. La frecuencia conjunta de referencia bajo independencia se calcula multiplicando las frecuencias marginales por tipo de vista, contraste y dirección. El Brier del riesgo se compara con la constante que predice la frecuencia observada en la misma muestra. También se informa el área bajo la curva ROC y las frecuencias por cuartil.
- En los 480 pares, se informa el error absoluto de la brecha antes y después de la diferencia, el signo y la fracción recuperada, definida como suma de brechas estimadas dividida por la suma de las verdaderas. Se desglosan las cuatro primeras ventanas activas, las ventanas de control en (0,10, 0,12] y aquellas con perfiles aún idénticos. Los marcadores de prefijos idénticos deben coincidir. Su Brier se compara con una referencia que solo sabe la prevalencia de cada evento en esa ventana de 143.
- Se mide el sesgo y el error absoluto en las 31.079 ventanas con recuperación simulada de 80 a 98 %. En los pares se descompone el error cuadrático de los dos integrantes a y b según (a² + b²)/2 = ((a + b)/2)² + ((a − b)/2)². El primer término mide el error común del punto medio. El segundo mide el error en la mitad de la diferencia. Se informan por separado las ventanas anteriores, las divergentes visibles y las difíciles, en las que el déficit del control está en (0,10, 0,12].
- Sobre las 96 manos completas se agregan el sesgo y error absoluto de nivel en la zona de interés, ambos términos de la descomposición después de divergir y las brechas por mano antes y después de la divergencia canónica, incluyendo los tramos aún invisibles. Se calculan las diferencias factoriales con 4.096 remuestreos pareados por mano y semilla 282071. Los percentiles del 95 % reflejan variación entre manos de selección y excluyen la variabilidad por repetir el entrenamiento.

Las medidas brutas del clasificador preceden a la decisión de admitir una cifra. Tanto la selección de pesos como estos contrastes utilizan 143. El resultado describe el comportamiento del modelo en desarrollo sintético y carece de validación clínica independiente.

### Repetibilidad entre inicializaciones

Se registra por separado el error de las dos semillas. Se usa la identidad que expresa el error cuadrático de la predicción media como la media de los errores cuadráticos individuales menos la media de las semidiferencias al cuadrado. Se aplica al nivel entre el 80 y el 98 %, al punto medio y la semidiferencia en ventanas divergentes visibles, y al Brier de cruce. La comparación permite reconocer ganancias debidas al promedio de errores opuestos. Dos inicializaciones no bastan para estimar con precisión la variación de un nuevo entrenamiento.
