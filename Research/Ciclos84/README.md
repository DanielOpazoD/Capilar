# Capilar · Cinco ciclos y una confirmación

**El 85 obtuvo tres aciertos más en 384 videos con recuperación. No confirmó una mejora conjunta de precisión y cobertura.** Los cuatro videos adicionales eran rápidos. El error aumentó, sobre todo en los lentos. Los dos controles que engañaron al 82B siguieron engañando al 85. Se conserva el 85 como candidato de investigación y el 82B como referencia previa. La app no se modificó.

[Abrir el laboratorio interactivo](Panel.html) · [Comparar los siete lectores en 960 videos](r89/Comun.csv) · [Ver las reglas](Protocolo.md) · [Reproducir](Reproducir.md)

## La confirmación que decide

El objetivo es medir desde que se empieza a retirar el dedo del operador hasta recuperar el 90 % del color del pulpejo según el simulador. El tiempo se observa hasta 10 s. Una cifra solo es válida si había cruce y se anunció después de alcanzarlo. Un acierto tiene menos de 0,50 s de error absoluto. Toda emisión anticipada o en ausencia de cruce cuenta como falso. Los videos sin perfil se mantienen en los denominadores.

El 85 quedó elegido en Git antes de abrir la confirmación. El lote final incluye 96 manos nuevas. Cada mano produce dos recuperaciones filmadas con y sin rebote y seis controles. Los 384 positivos representan 192 recuperaciones distintas. Hay 576 negativos. La prueba usa imágenes sintéticas de la misma familia de simulación, con un nivel de exposición adicional. Es una prueba de generalización interna.

| Indicador en el mismo lote final | 82B | 85 |
|---|---:|---:|
| Cifras válidas | 105/384 (27,34 %) | 109/384 (28,39 %) |
| Aciertos entre cifras válidas | 92/105 (87,62 %) | 95/109 (87,16 %) |
| Aciertos entre todos los positivos | 23,96 % | 24,74 % |
| Error absoluto medio en válidas | 0,256 s | 0,265 s |
| Ambas versiones acertadas | 37/192 | 40/192 |
| Falsos en controles | 2/576 | 2/576 |
| Falsos nuevos frente al 82B | — | 0 |
| Emisiones antes del cruce | 0 | 0 |
| Cifras válidas desde 6 s | 13/128 | 13/128 |
| Aciertos desde 6 s | 9/128 | 9/128 |
| Error medio desde 6 s | 0,379 s | 0,399 s |

De los 275 positivos en los que el 85 no dio una cifra válida, todos quedaron sin medición. La precisión del 87,16 % describe las 109 cifras válidas, no todo el banco. Entre las 111 emisiones, incluidas las falsas, acertó el 85,59 %. Los dos controles falsos fueron detenciones con modulación cromática que imita el retorno de color.

Con 10.000 remuestreos de manos por brazo, la diferencia de cobertura fue +1,04 puntos porcentuales (intervalo del 95 % de +0,26 a +2,08), la diferencia en aciertos sobre todos los positivos fue +0,78 puntos (−0,26 a +1,82) y la diferencia de error medio fue +0,009 s (−0,005 a +0,026). En las 105 mediciones comunes, el error pasó de 0,256 a 0,258 s. La ganancia de aciertos se concentró en el brazo de contraste original. El de contraste ampliado quedó en 69 aciertos con ambos lectores. Ver [análisis pareado](r89/Pares.json).

| Duración de la recuperación | Positivos | Aciertos 82B | Aciertos 85 | Cifras válidas 85 |
|---|---:|---:|---:|---:|
| Menos de 3 s | 124 | 44 | 45 | 52 |
| 3 a menos de 4 s | 68 | 27 | 29 | 32 |
| 4 a menos de 6 s | 64 | 12 | 12 | 12 |
| 6 a menos de 8 s | 64 | 6 | 6 | 9 |
| 8 a 9,5 s | 64 | 3 | 3 | 4 |

## Cómo se eligió cada paso

Cada fila tiene 48 manos diferentes, 192 películas positivas y 288 controles. Las flechas comparan la referencia y la propuesta dentro de la misma fila. Las condiciones se fijaron antes de leer los resultados. No sumar los porcentajes ni comparar filas como si fueran la misma población.

| Ciclo y pregunta | Referencia | Cifras válidas | Aciertos | Error medio en s | Falsos antes y después | Decisión |
|---|---|---:|---:|---:|---:|---|
| [84](r84/Hipotesis.md) ¿Se puede fechar mejor el cruce? | 82B | 55 → 55 | 51 → 51 | 0,198 → 0,182 | 1 → 1 | Conservar el reloj |
| [85](r85/Hipotesis.md) ¿Qué controles parecen cruces? | 84 | 56 → 59 | 47 → 50 | 0,253 → 0,249 | 2 → 2 | Conservar los rescates |
| [86](r86/Hipotesis.md) ¿Persiste el cambio en 13 zonas? | 85 | 55 → 58 | 50 → 52 | 0,234 → 0,242 | 1 → 1 | Descartar por precisión y error |
| [87](r87/Hipotesis.md) ¿Sigue pendiente el cruce? | 85 | 59 → 59 | 52 → 52 | 0,247 → 0,247 | 0 → 0 | Descartar por empate |
| [88](r88/Hipotesis.md) ¿Podemos ignorar el rebote? | 85 | 50 → 52 | 44 → 45 | 0,251 → 0,267 | 0 → 0 | Descartar por precisión y error |

Las cinco revisiones con Gemini Neon se guardaron en cada carpeta. Las redes se probaron por familias con inicializaciones emparejadas. Los datos de desarrollo, incluidos resultados anteriores, sirvieron para elegir una regla por ciclo. El mismo conjunto de calibración se reutilizó y puede producir resultados optimistas.

## Qué aprendimos

**El problema más importante es la dependencia del rebote.** Entre 64 recuperaciones lentas, el 85 acertó en siete versiones con rebote y solo dos sin él. En la confirmación, la penalización más intensa del 88 redujo el cambio de fecha entre gemelos de 0,157 a 0,105 s. El error de las redes sin la selección de calidad permaneció en 0,844 s. Un reloj puede ser estable y estar equivocado. Este diagnóstico incluye los 190 pares con perfil en ambas tomas y es distinto del error del lector que sí puede abstenerse. Ver [consistencia](r89/Consistencia.json).

**La siguiente pregunta es óptica.** ¿Qué observación permite distinguir dos secuencias con el mismo cambio de color, una con perfusión y otra con una detención y luz móvil? Probaría una referencia de color en el mismo plano del pulpejo y una toma con exposición y balance de blancos fijos frente a otra en automático. Mantendría parejas de cruces lentos sin rebote y controles con la misma iluminación en ambas clases. Antes de interpretar el rendimiento como clínico se necesitan videos reales autorizados, anotaciones independientes y una prueba con sujetos y cámaras fuera del entrenamiento.

## Comparación secundaria de los siete lectores

Esta tabla se obtuvo después de congelar el 85 y no cambia el resultado de confirmación. Cada lector se ejecutó sobre las mismas 960 películas. Los siete emitieron en los mismos dos controles.

| Lector | Cifras válidas | Aciertos | Error medio | Aciertos desde 6 s | Pares acertados |
|---|---:|---:|---:|---:|---:|
| 82B | 105 | 92 | 0,256 s | 9 | 37 |
| 83 | 116 | 96 | 0,267 s | 9 | 40 |
| 84 | 105 | 92 | 0,258 s | 9 | 38 |
| 85 | 109 | 95 | 0,265 s | 9 | 40 |
| 86 | 116 | 99 | 0,285 s | 10 | 43 |
| 87 | 112 | 98 | 0,266 s | 10 | 43 |
| 88 | 113 | 99 | 0,275 s | 9 | 43 |

## Grabaciones breves

El [diagnóstico de entrada](entrada/README.md) separa el inicio del movimiento de la capacidad de medir el T90. En 116 manos simuladas distintas del piloto y con solo 0,45 s posteriores al inicio de la retirada, la visibilidad ubicó 113 movimientos a menos de 100 ms frente a 70 del método anterior. Exigir además flujo óptico redujo los aciertos a 112. Al terminar el video antes de la retirada, la visibilidad no propuso ninguna en 116 controles. Es una evaluación de movimiento, no de falsos de T90. El lector local usa la visibilidad para orientar cuando no obtiene perfil y muestra el flujo como comprobación. No acorta el tiempo exigido para la medición.

## Recursos y controles

En los cinco ciclos se entrenaron 60 redes en 30 tareas L4 de Google Cloud, con hasta seis tareas simultáneas, 180.000 pasos y 17.280.000 presentaciones de perfiles incluidas repeticiones. Se enviaron solo código y perfiles sintéticos. El cómputo de 84–88 se estima en USD 1,26 incluyendo esperas. La estimación acumulada de 77 a 88 es de aproximadamente USD 9,29, sin certificar el saldo de créditos ni la factura. La estimación excluye tráfico, almacenamiento e impuestos. Se verificó la retirada de recursos temporales y la restauración de servicios y permisos. [Informe de nube](Nube.json). El lote final fue solo de evaluación local.

Se comprobaron 2.016 prefijos de películas emparejadas. Los 3.360 videos de la serie corresponden a 336 manos nuevas. Se releyeron individualmente 138 del lote final sin cambios en las decisiones de admisión y con una diferencia temporal máxima de 0,021 s. El análisis publicado utiliza las lecturas en lote. Las cinco rondas siguientes al 83 son experimentales y no están validadas clínicamente.
