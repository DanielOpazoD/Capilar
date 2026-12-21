# Capilar 216 · Contraste emparejado y degradación de la señal

[Modelo](../train216.py) · [Lector](../inferir216.py) · [Entrenador](entrenar216.py) · [Banco congelado](matrices.json) · [Pesos](pesos) · [Historial](Entrenamiento.json) · [Verificación por red](CPU.json) · [Sensibilidad por familia](Estres.json) · [Recursos](Nube.json)

## Preguntas y diseño

¿Ayuda a reconocer una recuperación el contraste explícito con una detención simulada en la misma mano? ¿Cambia la respuesta si la red aprende con perfiles degradados?

Para separar estos efectos se entrenan cuatro variantes de la misma arquitectura, con dos réplicas de cada una. La red conserva los 299.833 parámetros de la familia 0 del ciclo 213, una referencia media, 13 zonas y una única distribución temporal. La información anterior y posterior de la secuencia se usa de forma retrospectiva. El ciclo 213 incorporaba una penalización de orden uniforme. Aquí el brazo de referencia elimina esa penalización y se compara con el conjunto de contraste y ponderación. Este diseño no aísla el beneficio de ponderar frente a un contraste uniforme.

| Familia | Pesos | Contraste ponderado | Degradación de entrenamiento |
|---|---|---|---|
| 0 | 0 y 1 | Sin | Sin |
| 1 | 2 y 3 | Con | Sin |
| 2 | 4 y 5 | Sin | Con |
| 3 | 6 y 7 | Con | Con |

El banco es idéntico al del [ciclo 213](../../Ciclos210/nube/matrices.json). Se cotejaron el archivo completo y las huellas de cada matriz. Google Cloud solo recibió el entrenador, el modelo y matrices sintéticas de aprendizaje y selección. Los videos reales y los exámenes independientes quedaron fuera.

| Banco | Perfiles | Cruces | Controles | Pares de la misma mano | Con trayectoria óptica |
|---|---:|---:|---:|---:|---:|
| Aprendizaje | 6.285 | 2.858 | 3.427 | 1.720 | 5.423 |
| Selección 143 | 1.915 | 862 | 1.053 | 480 | 1.819 |

Cada lote de 96 contiene 24 pares y otros 48 perfiles históricos. Todos los brazos comparten el mismo muestreo por réplica. Los generadores para inicializar la red, muestrear los lotes y degradar los perfiles están separados. El entrenamiento conserva las pérdidas de cruce y tiempo, suficiencia a dos márgenes, detención cercana y trayectoria óptica. La selección de pesos utiliza siempre la misma función de verificación sobre perfiles sin alterar.

## Intervenciones

**Contraste.** La evidencia individual se calcula como el logaritmo de la razón entre la probabilidad de cruce y la de ausencia de cruce. Para cada par se resta la evidencia del control a la de la recuperación, obteniendo el margen *d*. El entrenamiento añade 0,25 veces el promedio ponderado de `softplus(0,5 − d)`. Los pesos `0,5 + sigmoide(0,5 − d)` son mayores cuando la red confunde o separa poco al par. Se normalizan dentro del lote y quedan fuera del cálculo de gradientes. Ningún perfil recibe como entrada las observaciones o etiquetas del otro.

**Degradación.** Se sortean dos alteraciones independientes con probabilidad 0,5 cada una. Cada par recibe exactamente el mismo sorteo. La primera usa un reposo sRGB virtual entre 0,20 y 0,82 para reconstruir la intensidad compatible con el [campo óptico](../../Ciclos168/campo168.py). Se redondean color y reposo a 7 u 8 bits y se devuelve la señal a su escala de cuatro veces la diferencia logarítmica. La mezcla incluye entre el 25 % y el 75 % de ese resultado en los 45 canales de color. Se preservan los ceros y los valores fuera del rango compatible con el reposo supuesto. La segunda sustituye entre el 10 % y el 40 % de una ventana interior por información de la anterior en todos los canales. Se conservan las etiquetas originales.

La perturbación ocurre después de extraer los perfiles. En particular, el redondeo deja sin cambios la calidad, los gradientes espaciales y la dispersión entre referencias. Este modelo de degradación permite poner a prueba dos mecanismos concretos. Quedan fuera la recompresión de píxeles, la predicción temporal del códec, los errores de seguimiento y la frecuencia real de cada defecto en un iPhone.

## Interfaz y comprobaciones

`inferir216.infer(x)` recibe una matriz finita de dimensiones `[n,38,92]` y devuelve `[n,4,156]`. Cada familia promedia las dos salidas de sus réplicas, con el orden del 213.

| Columnas desde cero | Contenido |
|---|---|
| 0–37 | Probabilidad de cada ventana temporal |
| 38 | Probabilidad de ausencia de cruce |
| 39–40 | Probabilidades de cruce con error inferior a 0,5 y 1 s |
| 41 | Probabilidad de detención entre 85 y menos de 90 % |
| 42–155 | Tres cuantiles del déficit óptico por ventana |

Las probabilidades de suficiencia se verifican en orden creciente y acotadas por la de cruce, con tolerancia de 0,000002. Al usar el promedio de las réplicas, la probabilidad de suficiencia sigue siendo un promedio de predicciones individuales. Su calibración para una decisión conjunta debe evaluarse aparte.

La [prueba de sensibilidad](estres.py) toma los perfiles de selección originales y tres variantes con redondeo a 7 bits sin mezclar, repetición completa de una ventana interior o ambos cambios. Los perfiles de cada par comparten el reposo virtual y la elección de ventana. Se compara el mismo escenario en las cuatro familias. Es una comprobación de desarrollo, porque 143 también intervino en la selección de los pesos. No corresponde a una estimación de rendimiento clínico.

## Reproducción

Desde esta carpeta, la auditoría de los archivos requiere únicamente Python. Las demás pruebas usan NumPy y PyTorch. Las dos últimas necesitan el banco local congelado.

```sh
python3 -B auditar.py
python3 -B pruebas216.py
python3 -B comprobar.py
python3 -B comprobar.py --banco ../../../build/ciclos216/nube/banco216.npz
python3 -B estres.py --banco ../../../build/ciclos216/nube/banco216.npz
```
