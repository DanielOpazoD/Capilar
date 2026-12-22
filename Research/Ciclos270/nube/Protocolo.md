# Capilar 270 · Déficit canónico e incertidumbre compartida

## Pregunta

Una predicción puede resistir cambios de luz o movimiento y seguir siendo incorrecta. Se investiga por separado si la red reconstruye la trayectoria del tejido, si responde con el orden correcto al cruce y a la detención, y si sabe cuándo dos vistas distintas pueden equivocarse en la misma dirección.

## Datos

Se utilizan únicamente perfiles sintéticos de las campañas 125, 131 y 137 para entrenar. La campaña 143 selecciona el paso de cada red. El protocolo no emplea videos reales, campañas posteriores ni material reservado.

El [constructor](preparar270.py) conserva los perfiles de 38 ventanas por 92 señales. Verifica las claves de las celdas, la igualdad de los perfiles y las identidades de los pares contra las matrices de cada campaña. Recupera el campo `canonical` de la simulación por su clave exacta y comprueba que ninguna mano se comparte entre campañas. Este campo representa el déficit adimensional de recuperación simulado en cada ventana. El 90 % de recuperación corresponde a un déficit de 0,10. Un déficit negativo representa sobrepaso. Las tomas sin curva válida se excluyen de las pérdidas y métricas del déficit. Se mantienen para detectar ausencia de cruce.

| Conjunto | Manos | Tomas | Con curva | Cambiaron de etiqueta frente a 265 | Mayor cambio absoluto por ventana | Manos con ocho vistas |
|---|---:|---:|---:|---:|---:|---:|
| Entrenamiento | 716 | 5.709 | 5.423 | 2.141 | 0,04226 | 286 |
| Selección | 240 | 1.915 | 1.819 | 633 | 0,03833 | 96 |

Cada mano del contraste dispone de una recuperación y un control en cuatro condiciones. Se compara la toma limpia con la de iluminación y movimiento combinados, y la de iluminación aislada con la de movimiento aislado. Se exige identidad de la curva canónica y del desenlace en ambas vistas. Por mano resultan dos pares de cruces y dos de controles. La columna 44 de las etiquetas almacena el índice de la otra vista, o −1 si está ausente. Las etiquetas jamás se pasan al lector.

## Diseño factorial

| Familia | Covarianza temporal de rango uno | Consistencia entre vistas | Redes |
|---|---|---|---|
| 0 · Marginal | Ausente | Ausente | 0 y 1 |
| 1 · Temporal | Presente | Ausente | 2 y 3 |
| 2 · Vistas | Ausente | Presente | 4 y 5 |
| 3 · Combinada | Presente | Presente | 6 y 7 |

Cada paso entrena con 24 pares de cruce y control y 48 perfiles libres. Se añaden seis grupos de cuatro tomas con vista A y B para un mismo cruce y su control. Se usan las mismas inicializaciones y secuencias de muestreo por semilla. Todas las familias reciben la pérdida de discriminación de cruce y control. Las familias 2 y 3 añaden penalizaciones por diferencias entre vistas de la trayectoria estimada, de la probabilidad de cruce y de la fecha condicionada a un evento real.

Una red recurrente bidireccional predice retrospectivamente la distribución temporal del cruce y el déficit canónico. La escala del error puede variar en cada ventana. La matriz de covarianza propuesta es `diag(d²) + u uᵀ`. Las familias 0 y 2 fijan u en cero. En las otras, el término de rango uno permite que una misma perturbación afecte varias ventanas con distintas magnitudes y signos. No presupone una causa identificable. La función de coste combina log-verosimilitud normal marginal y conjunta, error robusto del déficit y Brier para la probabilidad de déficit menor o igual a 0,10. Para seleccionar el paso se combina la puntuación del reloj con 0,14 veces la pérdida marginal logarítmica por ventana, usando el mismo criterio en todas las redes.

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
- Los efectos de los dos factores y de su interacción se estiman por diferencias pareadas, con 4.096 remuestreos de manos completas y semilla 270071. Los intervalos percentiles del 95 % no representan incertidumbre por repetir el entrenamiento.

Las medidas brutas del clasificador preceden a la decisión de admitir una cifra. Tanto la selección de pesos como estos contrastes utilizan 143. El resultado describe el comportamiento del modelo en desarrollo sintético y carece de validación clínica independiente.
