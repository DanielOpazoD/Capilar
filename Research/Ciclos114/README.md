# Capilar 114–118 · ¿Cuándo podemos afirmar que el color volvió?

**Mantengo el 85 como referencia de investigación.** El candidato 117 mejora el error medio y cubre cinco recuperaciones más en el examen principal. En los tres bancos conserva exactamente los tres falsos del 85. Uno de ellos lo había evitado el 82B. Esto incumple la condición de no agregar falsos frente a cualquiera de los dos lectores. [Dictamen](r119/Dictamen.json). La app conserva su cálculo del T90. En el código de iPhone se incorporó una guía opcional antes de grabar. Falta probarla en un teléfono físico.

[Abrir el laboratorio con 28 videos](Panel.html) · [Tablas por duración, guante y cámara](Tablas.md) · [CSV principal](r119/Lecturas.csv) · [CSV de deriva](r119/LecturasDeriva.csv) · [CSV de luz y movimiento](r119/LecturasEstres.csv)

## Confirmación en 960 videos sintéticos

| Medida | 82B | 85 | 117 |
|---|---:|---:|---:|
| Cifras válidas entre 384 recuperaciones | 76 | 83 | 88 |
| Cobertura | 19,8 % | 21,6 % | 22,9 % |
| Cifras con menos de 0,50 s de error | 63 | 69 | 74 |
| Aciertos entre cifras válidas | 82,9 % | 83,1 % | 84,1 % |
| Aciertos entre las 384 recuperaciones | 16,4 % | 18,0 % | 19,3 % |
| Error absoluto medio entre válidas | 0,305 s | 0,308 s | 0,271 s |
| Falsos en 576 controles | 1 | 2 | 2 |
| Cifras desde 6 s entre 128 recuperaciones | 4 | 4 | 4 |
| Aciertos desde 6 s | 2 | 2 | 3 |

La cobertura cuenta las recuperaciones con una cifra válida, aun si el tiempo es inexacto. Un falso es anunciar un cruce en un control o antes de que ocurra. El error se mide desde el inicio de retirada y la meta es el 90 % del cambio simulado. La fecha estimada del cruce es retrospectiva. El anuncio del 117 ocurre a los 9,9 s de la retirada estimada, con mediana de 6,88 s de espera después del T90 real simulado en el examen principal. No se evaluó un lector en vivo.

* Hubo 82 mediciones válidas comunes. En 54 bajó el error y en 28 subió. Cuatro pasaron a ser aciertos y tres dejaron de serlo. El 117 agregó seis cifras con cinco aciertos y retiró un acierto anterior. [Cambios y demoras](r119/Detalle.json).
* Con 10.000 remuestreos por mano el intervalo descriptivo del 95 % para el cambio de error medio va de −0,074 a −0,001 s. Para el cambio de cobertura va de 0 a +2,86 puntos porcentuales y para la proporción de aciertos entre cifras, de −6,32 a +7,08 puntos. La ganancia en precisión sigue siendo incierta.
* El brazo de contraste aumentado dio 58/68 aciertos frente a 56/65 del 85. El testigo dio 16/20 frente a 13/18. Con guante se mantuvieron 27 aciertos. La mejora neta de cinco ocurrió sin guante. Entre 6 y 10 s hubo 124 abstenciones en 128 recuperaciones. Con tan pocas cifras sería prematuro concluir que se resolvieron los rellenos lentos.

## Los dos errores en los que vale la pena detenerse

En el laboratorio, seleccionar **Confirmación** y las dos últimas parejas. Se deja fija la mano y se interrumpe la recuperación de B inmediatamente antes del 90 %. Los porcentajes exactos los conoce el simulador. El lector recibe las imágenes.

| Mano | T90 de A | Tope de B | Tiempo 117 en A | Tiempo 117 en B | Voto del 116 en A y B |
|---|---:|---:|---:|---:|---:|
| 5200009 | 2,404 s | 89,37 % | 2,492 s | 2,483 s | 0,818 y 0,706 |
| 5200013 | 3,076 s | 89,30 % | 2,803 s | 2,875 s | 0,996 y 0,312 |

En la primera mano el 82B se abstuvo ante B. El 85 la aceptó y el 110 dio un voto de 0,689, suficiente para superar el veto por discrepancia. En la segunda, 82B y 85 aceptaron B. El voto de 0,322 del 110 superó el umbral más permisivo de 0,10. En ambas faltó el aviso de recorte que habría obligado a consultar la corroboración óptica. En la primera, incluso el 116 apoyaba el cruce falso.

Se distinguen así dos problemas. En un caso falla la evidencia visual y en el otro la regla permite heredar una fecha pese al desacuerdo. Al comparar las últimas cuatro ventanas de cada pareja, las diferencias absolutas medias entre los 127 puntos RGB fueron 2,84 y 2,68 niveles sobre 255. Queda señal residual que explorar. Estos dos ejemplos no establecen un límite físico universal. [Cálculo pareado](pares.py) · [Datos](r119/Detenciones.json).

## Qué resiste y qué empeora

| Examen separado | Cifras 85 → 117 | Aciertos 85 → 117 | Error medio 85 → 117 | Falsos 85 → 117 |
|---|---:|---:|---:|---:|
| Deriva cromática, 96 recuperaciones y 96 controles | 12 → 12 | 9 → 9 | 0,345 → 0,284 s | 1 → 1 |
| Luz y movimiento, 384 recuperaciones y 384 controles | 84 → 85 | 72 → 75 | 0,260 → 0,247 s | 0 → 0 |

La deriva conservó una lectura falsa de 7,66 s en una detención. En luz y movimiento los errores de al menos un segundo aumentaron de uno a cuatro, aunque bajó el promedio. Los siete lectores se compararon con los mismos videos en cada banco. La corroboración del 116 no cambió las cifras de la etapa 115 en estos tres exámenes. El beneficio del conjunto no se puede atribuir a las doce redes nuevas.

**Referencias de luz.** Ante cambios artificiales de la falange sobre los perfiles del examen, la fecha interna se desplazó 0,516 s en la familia fija y 0,118 s en la adaptativa entrenada con perturbaciones. Ante cambios del halo, 0,225 y 0,081 s. En perfiles originales el error de fecha interna fue algo mayor en la segunda familia, 0,851 frente a 0,827 s. Cuando se alteraron a la vez tejido y referencia, con atenuación del primer canal, ambas superaron un segundo de desplazamiento. Se conservan las [cuatro variantes](r119/Referencias.json). Una fecha interna no equivale a un anuncio.

**Riesgo de error compartido.** De 112 recuperaciones en que los relojes internos del 111 discreparon menos de 0,25 s, en 38 ambos erraron por medio segundo o más. A igualdad de tamaño, 187 recuperaciones seleccionadas por riesgo dejaron 49 errores simultáneos frente a 65 por concordancia y 63 por calidad. El intervalo central de 1.000 permutaciones por mano fue de 53 a 73. Sin embargo, en las 126 recuperaciones lentas con perfil el ajuste interno de fecha aumentó el error medio de 0,780 a 0,864 s antes de filtrar. Conviene investigar por separado la decisión de medir y el cálculo del tiempo.

## Siguiente contraste

Evaluaría en nuevas manos un modelo que estime la diferencia residual respecto del 90 % y su incertidumbre en cada zona. Compararía una recuperación que continúa con otra que se detiene, sin dar por buena una fecha por haberla aceptado antes. Incluiría un reloj específico para pendientes lentas, contra el actual sin corrección. Exigiría además controlar los errores superiores a un segundo y la demora de anuncio. Estas hipótesis nacieron tras abrir el examen y requieren otra confirmación. Conservaría la cobertura en el denominador y la regla por identidad frente a ambos lectores.

## Las cinco decisiones de ingeniería

1. **[114 · ¿Hubo recuperación suficiente?](r114/README.md)** Reexaminar una cifra heredada con el final observado. El voto terminal del 110 pesa un 70 % y la media de las tres últimas ventanas, un 30 %. Si 82B y 85 aceptaron la toma, el veto exige un voto menor que 0,10. Si alguno se abstuvo, menor que 0,50. En desarrollo desapareció el falso de deriva que bloqueó al 110. Ese caso ya era conocido.
2. **[115 · ¿Qué parte de la señal se perdió?](r115/README.md)** Al aumentar un 25 % el rojo en señales históricas, recortarlo desplazó en medio segundo o más 58 de 376 fechas internas del 110. El aviso detectó 53 de esos cambios, pero se activó en 160 tomas. Usarlo como veto general habría eliminado información útil.
3. **[116 · ¿Qué zona representa la iluminación?](r116/Hipotesis.md)** Se comparó una referencia fija con una mezcla aprendida por canal, con y sin alteraciones ópticas en entrenamiento. Las doce redes comparten grafo anatómico y tres semillas por variante. El comentario de red116.py sobre cuatro grafos describe el antecedente del 110. En este ensayo cambian la referencia óptica y la perturbación. El voto de las redes comprueba admisiones dudosas ante recorte de color.
4. **[117 · ¿Coinciden porque ambos relojes se equivocan?](r117/README.md)** Dos modelos logísticos estiman riesgo de ausencia de cruce y de error simultáneo de los relojes del 111. El ajuste Huber corrige el tiempo con cambios limitados a 0,42 s sobre fechas heredadas. Las aperturas adicionales exigen una propuesta admisible y corroboración del 116. Se impide reabrir una fecha vetada. El [análisis de riesgo](r119/Secundario.json) es descriptivo a igual número de casos dentro de grupos de duración y calidad.
5. **[118 · ¿Se mantiene el mismo tejido?](r118/README.md)** El centro cambió como máximo 0,917 píxeles en la imagen de 48 × 80 entre los 93 pares con ambos perfiles. La modificación cromática cambió la disponibilidad de un perfil en 1 de 96 pares. La guía de luz de iPhone comprueba un círculo fijo antes de grabar. No confirma qué tejido hay dentro. El código compila para iPhone en Release y para pruebas sin firma. [Ensayo de captura y limitaciones](captura/README.md).

Las [observaciones iniciales](r114/Neon.md), la [crítica del ajuste](r117/Neon.md) y la [revisión de captura](r118/Neon.md) se solicitaron a Gemini 4 Neon con esfuerzo xhigh. Se contrastaron con los registros. Las propuestas del revisor no son resultados de verificación.

## Alcance y reproducción

La [regla de decisión](Protocolo.md) se fijó antes del examen. El [sello del lector](r119/Sello.json) incluye la política y los doce pesos. El [simulador](simulador/README.md) produjo 1.920 MP4 distintos de 240 manos nuevas, 110 con guante. En [16 ausencias](simulador/Ausencias.json) se reprodujeron 13 discordancias al identificar la retirada y tres pérdidas de seguimiento. Se conservan en los denominadores. Los tres exámenes comparten generador y sus variantes dentro de cada mano son dependientes. No se utilizó la reserva 2.1.5.

## Cómputo y auditoría

[Google Cloud](Nube.json) ejecutó seis tareas L4 en dos regiones. El máximo simultáneo observado fue tres. Las doce redes de 124.357 parámetros cada una completaron 36.000 pasos en total, con 3.456.000 presentaciones de perfiles. Se usaron 6.968 perfiles sintéticos históricos para entrenar y 480 para elegir el punto de parada. No se subieron videos personales. Se retiraron los recursos temporales y se restauraron los servicios. El coste estimado con compilación y esperas fue de USD 0,6729. El acumulado estimado desde el 77 es USD 15,816 de los USD 100 autorizados. No se verificaron la factura ni el saldo de créditos. [Método de estimación](nube/README.md).

La [relectura individual](r119/RelecturaTotal.json) de los 960 MP4 principales reprodujo las decisiones de emitir o abstenerse en 82B, 85 y 117. La diferencia máxima de fecha entre el procesamiento individual y por lote fue de 0,000789 ms. La prueba comprueba la coherencia entre formas de ejecutar el mismo modelo.

El lector se selló en el commit 7f30131. El primer intento de recomputar con Python 3.9 en el Mac detectó diferencias de redondeo en sumas de errores. Se corrigió el lanzador para invocar el mismo intérprete de evaluación. Python 3.12 reprodujo exactamente los tres informes. No se modificaron el verificador sellado, el lector ni los criterios.

Para recomputar el dictamen, los análisis y las tablas desde la carpeta de este informe, con Python 3.12 y sin servicios externos, ejecutar

```sh
python3.12 -B verificar.py
python3.12 -B auditoria/pruebas.py
python3.12 -B nube/auditar.py
python3.12 -B comprobar_relectura.py
python3.12 -B detalle.py
python3.12 -B analisis.py
```

Para probar el lector en el repositorio completo con el entorno local de PyTorch, NumPy y OpenCV, ejecutar desde Research/Ciclos114

```sh
. ./entorno.sh
../../build/r63/verificar/.venv/bin/python -B lector114.py r119/119-0-0.mp4
```

El ZIP incluye el panel, ejemplos sintéticos, tablas y registros de auditoría. El lector completo usa etapas y pesos de ciclos anteriores del repositorio. La reproducción de todos los entrenamientos requiere también sus bancos históricos. El panel utiliza ejemplos elegidos después de observar los resultados y muestra votos internos de las redes. Sólo las tablas del conjunto completo sirven para medir rendimiento.
