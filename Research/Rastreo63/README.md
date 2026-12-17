# Capilar 63 · Seguimiento del pulpejo bajo reflejos

17 de diciembre de 2026. Investigación con MP4 simulados, sin validación clínica. Se conserva la aplicación existente en iPhone y macOS. Esta versión es un lector de laboratorio que funciona en el Mac.

## Qué mejoró

En 1.536 videos con luz intensa, el seguimiento local redujo el error medio de posición de 1,76 a 0,88 píxeles sobre una imagen de 90 píxeles de ancho. Se añadieron 17 mediciones, 14 con error inferior a medio segundo. Las 17 corresponden a recuperaciones sin brillo intenso superpuesto al cruce. **En los 346 cruces con superposición intensa comprobada, ambas versiones dieron dos tiempos y ninguno fue acertado.**

Se compara con 62 con consenso, que incluye decisiones de motores anteriores. El primer número de cada par es 62 y el segundo, 63. En todas las filas se usaron exactamente los mismos videos para ambos lectores.

| Prueba | Cruces | Tiempos válidos | Cobertura | Aciertos < 0,50 s | Precisión | Error medio absoluto | Falsos |
|---|---:|---:|---:|---:|---:|---:|---:|
| Reflejos intensos | 1.024 | 11 → 28 | 1,07 → 2,73 % | 5 → 19 | 45,5 → 67,9 % | 0,490 → 0,360 s | 1 → 1 |
| Luz habitual | 512 | 92 → 103 | 17,97 → 20,12 % | 60 → 70 | 65,2 → 68,0 % | 0,492 → 0,462 s | 0 → 0 |
| Examen completo | 1.536 | 103 → 131 | 6,71 → 8,53 % | 65 → 89 | 63,1 → 67,9 % | 0,492 → 0,440 s | 1 → 1 |

- Se analizaron 2.304 videos de 192 manos con 768 controles sin cruce. Las 28 cifras añadidas proceden de 24 manos. De ellas, 24 tienen error menor de 0,50 s. Hubo 22 incorporaciones por debajo de 3 s y seis entre 3 y 6 s. En los 960 cruces de 6 s o más ambos lectores dieron 34 tiempos, con 19 aciertos. La cobertura total sigue baja.
- La cobertura divide los tiempos válidos por todos los cruces, incluidos los que carecen de anclaje. La precisión divide los aciertos por las cifras válidas. Un tiempo sin cruce o emitido antes de que ocurra el cruce real es un falso positivo. El falso heredado se conserva y se muestra en el visor. En otro banco de 600 controles difíciles hubo cero propuestas de 63, incluso sin aplicar las exclusiones de 60. En 468 de esos controles se pudo fijar el pulpejo.
- En el grupo intenso la ganancia de cobertura fue de 1,66 puntos porcentuales. El intervalo descriptivo del 95 % va de 0,88 a 2,54 puntos, con 6.000 remuestreos de manos completas. La variación del error medio en ese grupo tiene un intervalo de −0,303 a +0,014 s, que incluye cero. El percentil 90 subió ligeramente de 0,823 a 0,838 s. Los resultados no garantizan la misma precisión en grabaciones de personas.
- En los videos intensos hubo 151 recuperaciones sin anclaje y una sin suficiente superficie para clasificar el brillo. Para las restantes se definió solapamiento si al menos tres de doce puntos materiales visibles recibieron luz añadida de 0,10 o más en algún instante a ±0,45 s del cruce real. La definición usa etiquetas del simulador solo en la auditoría retrospectiva.

## Identidad del tejido y del tiempo

Se mide el tiempo desde el primer movimiento de retirada del operador hasta el 90 % de recuperación de las 13 zonas ponderadas del simulador. El programa detecta la retirada en el video. Toma 64 muestras entre 0,35 y 9,80 s y conserva el horizonte de 10 s. La evidencia se comprueba al completar la ventana. El día de la evaluación no se usaron grabaciones personales ni la reserva 2.1.5.

La red compara una cuadrícula de 8 × 6 puntos con una plantilla temprana. Reconstruye el desplazamiento residual en el plano de la imagen, estima giro, inclinación y deformación y remuestrea las características del tejido. Separa contrastes de color en intensidad lineal y resta peso a las zonas con intensidad especular alta, saturación o geometría incierta. La supervisión espacial procede de una superficie con profundidad simulada. En un video monocular real no se ha demostrado la recuperación de la profundidad métrica.

En los 859.264 puntos centrales visibles de la serie intensa, la proporción con error de hasta un píxel subió de 46,7 a 68,0 %. El error bajó en 112 de las 113 manos evaluables. En los 106.874 puntos con luz intensa bajó de 1,97 a 1,07 px. Con ángulos mayores de 2° en valor absoluto, el acierto de signo de giro e inclinación fue del 72,8 y 73,4 %, frente al 49,4 y 47,4 % anterior. Por tanto, el signo aún es incierto en aproximadamente una de cada cuatro observaciones. Los puntos de una misma mano no son muestras independientes.

El lector conserva las cifras previas y solo considera añadir una cuando el lector anterior se abstuvo. Se exige acuerdo entre el predictor de 62 y tres etapas de 63, una recuperación suficientemente completa, color visible en el cruce y un tramo de contraste compatible con el reposo durante 1,05 s. Se evalúa el reposo solo para descartar contradicciones. La política de ajuste quedó limitada a estimaciones de 0,8 a 4 s. El máximo desacuerdo permitido es 0,8 s. La dispersión entre modelos no equivale a un intervalo de confianza.

## Pruebas que ponen en duda el mecanismo

1. Al desactivar el remuestreo local en las nueve redes de la segunda etapa, los aciertos añadidos en la serie intensa bajaron de 14 a 11. Al desactivar solo la máscara óptica interna se mantuvieron en 14. El error del predictor antes de la abstención pasó de 0,925 a 0,955 y 0,991 s respectivamente. Las restantes redes y los vetos externos se mantuvieron.
2. En 448 videos de otras 64 manos se evaluó el mismo episodio con siete intervenciones. Al invertir el giro, la mediana del cambio de tiempo bruto entre los 47 pares con anclaje común fue 1,20 s. Al mover la luz en el tiempo fue 0,42 s en 41 pares. La invariancia sigue incompleta. Esta prueba no añadió ninguna cifra.
3. Se repitieron 48 recuperaciones rápidas con y sin un barrido centrado en el cruce. Sin barrido, la primera regla de 63 logró 21 aciertos. Con barrido logró uno. Añadió dos cifras erróneas en esta última condición. La precisión entre emitidas en esa condición cayó de 1/4 a 1/6. En los 38 pares con anclaje común, restar parte de la luz en el espacio lineal elevó el error medio de las nueve redes sin filtros de 1,23 a 1,30 s. Se descartó esa intervención.

## Protección activada y prueba en 80 manos nuevas

La adenda de 63 solo permite retirar tiempos adicionales. Hasta medio segundo después del cruce estimado se comprueban el mapa de intensidad especular, el velo sobre el área central y el aumento conjunto de los tres canales. Si se detecta contaminación, se conserva la decisión previa. En la revisión retrospectiva esta regla retiró los dos errores de la prueba dirigida y mantuvo las 28 propuestas del examen principal. Se fijó la regla antes de crear una réplica de 320 videos. Esta réplica evalúa recuperaciones rápidas con dos cronologías de brillo.

| Condición en la réplica | Válidos 62 → 63 | Aciertos 62 → 63 | Falsos 62 → 63 |
|---|---:|---:|---:|
| 80 recuperaciones con brillo tardío | 18 → 24 | 13 → 18 | 0 → 0 |
| 80 recuperaciones con brillo en el cruce | 7 → 7 | 2 → 2 | 0 → 0 |
| 160 controles sin cruce | 0 → 0 | 0 → 0 | 1 → 1 |
| Total | 25 → 31 | 15 → 20 | 1 → 1 |

La protección retiró otras dos cifras erróneas con el destello centrado. La cobertura pasó del 15,63 al 19,38 %, la precisión del 60,0 al 64,5 % y el error medio de 0,561 a 0,504 s. El intervalo descriptivo del cambio de precisión va de −3,0 a +13,4 puntos, por lo que no se puede excluir una pérdida de precisión fuera de estas muestras. Persistió un falso positivo heredado en un control de la réplica, distinto del falso del examen principal. Cero falsos nuevos es un recuento observado en estos bancos.

## Uso local en macOS

Abre **Informe.html** para explorar los resultados sin conexión. Hay cinco ejemplos simulados, una barra con 64 muestras temporales y marcas de seguimiento. El primer ejemplo se incluye en **ejemplo.mp4**. Abre **Laboratorio-63.command** para probar un archivo. Si usas el ZIP, extráelo completo y mantén juntas las carpetas Capilar y outputs. Solo se selecciona un archivo local. La prueba no envía video a Google Cloud.

Para una instalación nueva usa Python 3.12, FFmpeg y ffprobe. Desde la carpeta que contiene Capilar y outputs se puede preparar un entorno aislado y ejecutar el ejemplo con los siguientes comandos.

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r outputs/Capilar-63/requisitos.txt
zsh outputs/Capilar-63/Laboratorio-63.command outputs/Capilar-63/ejemplo.mp4
```

Para investigar una grabación autorizada, encuadra el pulpejo descubierto y una porción de falange, con 1 a 2 s de reposo, la presión prevista en el protocolo y al menos 10 s de imagen estable tras la retirada. Durante la grabación evita los reflejos sobre el área comprimida. Límite del archivo de 40 s. La nueva rama exige la ventana completa y puede abstenerse. El ejemplo debe devolver una hipótesis alrededor de 1,73 s, con T90 simulado de 1,78 s.

## Entrenamiento y trazabilidad

Tres GPU NVIDIA RTX PRO 6000 Blackwell de Google Cloud Run trabajaron en paralelo en cada una de tres rondas. Se generaron 3.840 MP4 de 320 manos de entrenamiento. Se extrajeron campos de 3.054 videos. Solo se transmitieron campos simulados de entrenamiento con etiquetas, índices de emparejamiento y código de trabajo. El entrenamiento produjo 15 redes y 3.734.400 exposiciones a secuencias con repetición y aumentos. La última fase usó 7.895 pares de la misma mano con y sin cruce y transformaciones monótonas del tiempo. Las predicciones de los exámenes se calcularon localmente.

La estimación de cómputo y compilación de esta ronda es de US$1,96 antes de créditos. Se aplicaron las tarifas de [Cloud Run](https://cloud.google.com/run/pricing) y [Cloud Build](https://cloud.google.com/build/pricing) al tiempo de espera del cliente y a la compilación. Incluye esperas que pueden no ser facturables. No incluye cargos distintos de cómputo o compilación y no sustituye el estado de cuenta. Se retiraron las tareas, el registro de imágenes, el depósito de objetos y las dos cuentas de servicio temporales. Se verificó el retorno a los servicios y permisos iniciales.

- **Plan.md**, **Politica.json** y **Adenda.md** documentan los criterios y el cambio posterior. Las 216 configuraciones de decisión se compararon solo en 1.008 videos de ajuste y 720 controles de calibración. La regla protegida tiene su propio sello.
- **Resultados.json** y **Decisiones.csv** conservan el examen principal. **Contrastes.csv** y **Coincidencia.csv** conservan las pruebas dirigidas originales. **Sonda.json** documenta la corrección de luz descartada. **ProteccionRetrospectiva.csv**, **Proteccion.json** y **Replica.csv** registran por separado el veto y su confirmación. En los CSV, las celdas de tiempo vacías indican abstención.
- El código está en **Capilar/Research/Rastreo63**. El paquete incluye pesos, registros de entrenamiento y el ejemplo. Las películas simuladas completas y las matrices de trabajo son regenerables y permanecen fuera del paquete. Los sellos verifican el código y los pesos de la comparación. No se suministran credenciales de nube.

El próximo experimento prioritario es separar las situaciones que todavía contienen contraste cromático aprovechable de las que ya perdieron toda la información durante el cruce. Harán falta grabaciones reales autorizadas, referencias de tiempo independientes y una prueba por participante, cámara y tono de piel para conocer la transferibilidad.
