# Capilar 496 · Persistencia espacial después del cruce

**Decisión.** Conservar este motor como evidencia auxiliar. En 64 manos de réplica y extra de Capilar 490 hubo seis propuestas para vídeos que 490 había dejado sin resultado. Cinco fueron útiles y una quedó del lado equivocado de los 8 s. Ninguna añadió una emisión en los 384 controles, pero el error de lado impide adoptar sin más todas las propuestas.

## Qué reconoce

El motor rehúsa medir cuando el centro retirado por el operador y el tejido registrado no concuerdan según 481. Exige una referencia de contacto admisible y un realineamiento aceptado, o el mismo centro. Después compara dos curvas y cinco vistas.

* El cambio de color de la zona inicialmente visible en 482 aporta una trayectoria del tejido. Se usa la serie observada, sin completar huecos con otras zonas.
* El contraste de 488 aporta una segunda normalización con luz estimada en la falange seguida. La señal se expresa en fracción residual respecto del origen estimado.
* La vista completa de 487 y las cuatro exclusiones de sectores comprueban si la evidencia depende de un sector concreto. Cada sector omitido deja gran parte de los mismos píxeles en las vistas restantes. Es una medida de sensibilidad espacial y no una multiplicación de observaciones independientes.

Cada curva conserva el primer cruce interpolado del 10 % de déficit. Si vuelve a subir se registra esa contradicción, sin reiniciar el cronómetro en un cruce posterior. Se comprueban los instantes sucesivos hasta el final, la fracción que persistió recuperada, el margen terminal frente al ruido y la estabilidad del resultado al excluir sectores. Un hueco después del cruce bloquea la corroboración. La persistencia de un déficit claramente mayor al 10 %, una reversión observada en ambas rutas o un salto tardío con alta dispersión pueden motivar un veto. El simple hecho de no poder observar no activa el veto.

El archivo histórico de 490 conserva agregados de cinco vistas y curvas de luz. No conserva la serie individual de cada celda de la superficie. Por ello la identidad depende del registro de 481 y de las celdas que 487 pudo seguir. La comparación con el centro anterior aporta una diferencia diagnóstica, sin contarla como otra observación independiente. El análisis es retrospectivo y utiliza cuadros posteriores a los 8 s.

## El cruce y el lado de los 8 segundos

Un cruce óptico puede ser defendible y su instante seguir siendo incierto. El motor compara el déficit a 8 s con el que se obtiene usando como referencia la primera amplitud visible a 0,5 s. Si la recuperación es monótona, esa amplitud limita por abajo la inicial. No cambia el objetivo T90. La sensibilidad de la estimación a esta hipótesis puede dejar sin resolver de qué lado de 8 s ocurrió el cruce.

La salida `predict(r)` se calcula únicamente con `trajectory`, `recenter`, `stability`, `local`, `occlusion` y `stationary`. Se comprobaron las 864 filas tanto completas como reducidas a esas seis señales. El resultado fue idéntico. El motor desconoce la clave de cada vídeo, la verdad programada, las parejas, la compresión, las redes y las decisiones de lectores finales.

| Campo | Lectura |
|---|---|
| `time` | Estimación de T90 si el cruce se corroboró. No basta para resolver el lado. |
| `side8` | −1 si se corrobora antes de 8 s, +1 si se apoya una prolongación y nulo si persiste la duda. Para una prolongación se informa la categoría. |
| `score` | Índice interno entre 0 y 1. Puede ser positivo aunque la corroboración falte. Carece de calibración clínica. |
| `veto`, `reason` | Contradicción observada y explicación. La ausencia de datos queda como abstención. |
| `views`, `retained`, `agreement` | Exclusiones con cruce, exclusiones que lo conservan y mediana del acuerdo entre zonas. |
| `window`, `persistence`, `rebound`, `contradictions` | Mínimo de muestras desde el cruce, fracción recuperada más baja, mayor exceso posterior de déficit respecto al 10 % y número de observaciones contradictorias entre ambas rutas. |
| `observed8`, `raw8`, `lateBound` | Déficit estimado a 8 s, mayor déficit relativo a la primera muestra y cruce más tardío bajo esa normalización de sensibilidad. |
| `priorDelta` | Diferencia de déficit terminal entre la ruta anterior y la de tejido corregido. |

## Auditoría en el histórico 490

Se exploraron las 32 manos de examen. Se congeló el algoritmo antes de medirlo por separado en las 64 manos de réplica y extra. Son series históricas conocidas del proyecto, sin equivalencia con una validación prospectiva. Cada mano produjo tres codificaciones de una recuperación, una detención y un control nulo. Los vídeos de la misma mano están relacionados. Los intervalos siguientes se refieren a tiempos físicos del simulador.

| Grupo | Recuperaciones | Controles | Cruces corroborados | Con lado resuelto | Útiles con lado resuelto | Error de lado | Falsos positivos |
|---|---:|---:|---:|---:|---:|---:|---:|
| Examen, exploratorio | 96 | 192 | 17 | 10 | 9 | 0 | 0 |
| Réplica | 96 | 192 | 13 | 8 | 6 | 1 | 0 |
| Extra | 96 | 192 | 16 | 9 | 5 | 2 | 0 |
| Réplica y extra | 192 | 384 | 29 | 17 | 11 | 3 | 0 |

Se aplicó la métrica histórica de Capilar. Una cifra es útil si queda antes de 8 s y el error absoluto es menor de 0,5 s. Para T90 de al menos 8 s se requiere clasificarlo como prolongado. Una emisión antes del cruce real o en un control cuenta como falso positivo. El instante de evaluación retrospectiva se fija en el origen detectado más 9,9 s, igual que en 490. El error de lado se contabiliza aparte.

En réplica y extra, usar el signo de `time − 8` sin exigir `side8` habría producido nueve errores de lado en 29 propuestas. Exigir el margen redujo los errores a tres entre 17 propuestas. Las 11 cifras del lado correcto tuvieron error medio de 0,432 s. De los 144 vídeos con recuperación entre 7,5 y 8,5 s, seis resolvieron el lado y solo tres acertaron. El reconocimiento de límites temporales sigue siendo el cuello de botella.

### Aportes entre abstenciones de 490

| Mano | Codificación | T90 programado | Propuesta de 496 | Evaluación |
|---|---|---:|---|---|
| 31043010 | CRF 18 | 8,30 s | Prolongado | Útil |
| 31043014 | RGB | 9,10 s | Prolongado | Útil |
| 31043026 | RGB | 8,13 s | Prolongado | Útil |
| 31044023 | CRF 18 | 2,47 s | 2,39 s | Útil |
| 31044028 | RGB | 5,23 s | 4,79 s | Útil |
| 31044031 | CRF 18 | 7,87 s | Prolongado | Error de lado |

Las dos cifras adicionales tuvieron un error medio de 0,264 s. En la banda 7,5–8,5 s hubo dos rescates útiles y un error de lado. Frente a 478R se sumarían siete decisiones, cinco útiles y dos errores de lado. Por ello conviene contrastar el lado con evidencia temporal adicional antes de ampliar la cobertura.

El veto señaló 22 controles y cuatro recuperaciones en réplica y extra. Entre las salidas previamente emitidas por 490 habría retirado un error de lado en la mano 31043013 y ninguna salida útil. En examen habría retirado un falso positivo por detención en 31042022. Ambos casos mostraron un salto de color muy tardío y una dispersión elevada. Estos recuentos pequeños no prueban seguridad fuera del simulador.

## Reproducción

Desde `Research/Ciclos492` con el histórico `../Ciclos486/Evaluacion490.jsonl` disponible.

```sh
source ./entorno.sh
"$P" -B evaluarPersistencia496.py
"$P" -B pruebasPersistencia496.py
```

[Resultados, variantes y huellas SHA-256](Persistencia496.json). Las doce pruebas ejercitan recuperación, detención, rebote, incertidumbre a 8 s, sectores discordantes, oclusión, identidad, metadatos e integridad del informe.
