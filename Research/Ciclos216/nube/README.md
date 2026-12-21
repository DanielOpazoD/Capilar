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

## Verificación numérica

Las ocho redes completaron 3.200 pasos. La selección retuvo estados entre los pasos 1.200 y 1.600. La mayor diferencia absoluta entre las pérdidas reproducidas en CPU y las registradas por las L4 fue de 0,00001408. Al invertir el orden de los perfiles, la mayor diferencia en una probabilidad fue inferior a 0,00000009. No hubo inversiones de las probabilidades de suficiencia.

### Réplicas por separado

La tabla resume el promedio de las dos métricas individuales de cada familia en los casos de selección. Una ordenación correcta significa mayor evidencia de cruce para la recuperación que para el control de la misma mano. RPS es el error cuadrático medio de la probabilidad acumulada en el tiempo. La puntuación Brier compara la predicción de acierto a 0,5 s con el desenlace observado. Un valor menor es mejor en las dos puntuaciones. Las últimas columnas cuentan perfiles con probabilidad bruta de cruce superior a 0,90. Esta probabilidad difiere de la fracción de recuperación de color que define T90.

| Familia | RPS | Brier de acierto | Pares ordenados de 480 | Cruces >0,90 de 862 | Controles >0,90 de 1.053 |
|---|---:|---:|---:|---:|---:|
| 0 | 0,06043 | 0,11497 | 459,5 | 465,5 | 20 |
| 1 | 0,06205 | 0,11089 | 458,5 | 431,5 | 16,5 |
| 2 | 0,06132 | 0,11323 | 457 | 442,5 | 22 |
| 3 | 0,06148 | 0,10877 | 457,5 | 415,5 | 15 |

El contraste emparejado disminuyó el número medio de controles con probabilidades altas, junto con el de recuperaciones verdaderas que las alcanzan. Su efecto sobre el orden de los pares fue pequeño e inconsistente entre los dos regímenes de degradación. Parte de la diferencia puede reflejar mayor cautela de las redes. En el brazo 2, por ejemplo, los controles por encima de 0,90 variaron de 15 a 29 entre las dos réplicas.

### Las dos réplicas combinadas

Se promedian las probabilidades antes de puntuar. La fecha es la media de la distribución temporal condicionada al cruce. En esta prueba se calcula para las 862 recuperaciones conocidas, independientemente de lo que habría decidido emitir el lector. Acertar exige error absoluto inferior a 0,5 s.

| Familia | Pares ordenados | Pares separados a 0,90 | Cruces >0,90 | Controles >0,90 | Aciertos de 862 | Error absoluto medio |
|---|---:|---:|---:|---:|---:|---:|
| 0 | 455 | 287 | 458 | 16 | 454 | 0,692 s |
| 1 | 457 | 244 | 412 | 12 | 454 | 0,714 s |
| 2 | 457 | 258 | 419 | 12 | 450 | 0,721 s |
| 3 | 458 | 247 | 400 | 10 | 458 | 0,712 s |

Se considera que un par está ordenado cuando la probabilidad de cruce de la recuperación supera a la del control en más de 0,000001. Queda separado a 0,90 si solo la recuperación supera ese corte. Por ejemplo, la familia 3 ordenó correctamente 458 pares. Al aplicar el corte, solo la recuperación lo superó en 247 pares, ambos perfiles en 7 y ninguno en 226. Así se explica que mejorar el orden entre dos perfiles pueda no aumentar la cobertura cuando se analiza uno solo.

| T90 simulado | Perfiles | Aciertos 0 | Aciertos 1 | Aciertos 2 | Aciertos 3 |
|---|---:|---:|---:|---:|---:|
| <3 s | 110 | 73 | 76 | 77 | 72 |
| 3–<6 s | 178 | 72 | 60 | 60 | 51 |
| 6–<8 s | 478 | 294 | 296 | 300 | 314 |
| 8–<10 s | 96 | 15 | 22 | 13 | 21 |

La combinación de los dos cambios acertó 20 casos más en 6–8 s y 21 menos en 3–6 s que el brazo 0. La ventaja de cuatro aciertos globales depende de la distribución de duraciones y coincide con un peor error medio. Es insuficiente para recomendar una sustitución general.

### Sensibilidad de la fecha y de la decisión

La tabla muestra el cambio absoluto medio de fecha frente al perfil original y los controles que pasaron de un lado al otro del corte de probabilidad de cruce de 0,90. Los cambios en controles se refieren a la perturbación combinada.

| Familia | Redondeo | Repetición | Ambos | Controles nuevos >0,90 | Controles que bajaron a ≤0,90 |
|---|---:|---:|---:|---:|---:|
| 0 | 0,133 s | 0,020 s | 0,137 s | 5 | 0 |
| 1 | 0,134 s | 0,020 s | 0,136 s | 2 | 1 |
| 2 | 0,128 s | 0,020 s | 0,132 s | 4 | 2 |
| 3 | 0,119 s | 0,019 s | 0,123 s | 4 | 1 |

En la familia 3, al combinar las dos perturbaciones, 42 cruces perdieron un acierto y 34 ganaron uno. El número de controles sobre el corte pasó de 10 a 13. La pequeña ventaja en estabilidad temporal no garantiza una fecha más exacta ni elimina los falsos positivos. Los datos justifican probar por separado la pérdida de información de color y la evolución de los casos de 3–6 s, antes de atribuir el problema a la repetición de ventanas. Las tasas de error y cobertura del lector final requieren una evaluación independiente con sus reglas de decisión.

## Ejecución

Cuatro tareas con una NVIDIA L4 cada una completaron 25.600 pasos y 2.457.600 presentaciones de perfiles contando repeticiones. Los intervalos de las cuatro tareas se solaparon durante 45,64 s. Esta duración describe concurrencia y no cuantifica utilización del procesador. La construcción de la imagen duró 545,64 s. Cada tarea tuvo un límite de 900 s y cero reintentos.

La estimación por compilación y duración del servicio fue de 0,2167 USD. Al incluir la espera de cada trabajo se estiman 0,4177 USD de los 4 USD previstos como límite de esta ronda. El acumulado estimado es de 25,0792 USD sobre un presupuesto de 100 USD. Los importes utilizan los supuestos de las rondas previas y excluyen almacenamiento, transferencia, impuestos, conversión y ajustes de la factura.

Se eliminaron los dos trabajos, los dos contenedores de almacenamiento, el repositorio de imágenes y las dos cuentas temporales. La verificación final confirmó que los servicios habilitados y las vinculaciones de cuentas de servicio del proyecto coincidían con los del inventario inicial.
