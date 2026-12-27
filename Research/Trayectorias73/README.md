# Capilar 73 · Dos tareas para una misma película

**Conclusión.** La nueva representación ayuda más a fechar una recuperación que a decidir si ocurrió. En 320 manos simuladas independientes, 73B añadió dos cifras, ambas a menos de medio segundo del T90, y mantuvo todos los falsos positivos anteriores. En un análisis separado, la segunda lectura de las 39 cifras previas redujo el error medio de 0,690 a 0,475 s. La cobertura de las recuperaciones lentas sigue siendo del 6,41 %. Se conserva la referencia de servicio.

Estudio de ingeniería con videos sintéticos. Las cifras se refieren al simulador. No se usaron pacientes, videos personales ni la reserva 2.1.5. Los resultados no demuestran rendimiento clínico ni superioridad sobre una persona con cronómetro. Ningún cambio en el motor Swift de Mac o iPhone.

## Qué se midió

El T90 se cuenta desde el primer movimiento de retirada del operador hasta que el déficit ponderado de las zonas comprimidas del pulpejo cae por primera vez al 10 % de su amplitud. El simulador conoce ese instante. El lector debe estimarlo a partir del video. Una cifra de 6,34 s puede comunicarse al segundo 9,90. Los dos tiempos tienen significados distintos. El límite de observación se aplica al inicio estimado, que puede diferir de la retirada simulada.

Por mano hay seis videos con dos recuperaciones de 6 a 9,5 s, dos detenciones parecidas bajo el umbral, una ausencia de recuperación y una recuperación activa sin cruce durante la observación. El examen incluye guantes, varios dedos, cambios de cámara, pausas, dobles componentes y rebotes de color. Estos escenarios deliberadamente difíciles no representan la frecuencia de cada situación en clínica. Los videos procesados por el modelo son individuales. Los pares solo se usan en el entrenamiento y el análisis posterior.

Una **cifra válida** se emitió tras un cruce simulado. Un **acierto** es una cifra válida cuyo error absoluto es estrictamente inferior a 0,50 s. La **cobertura** divide válidas por todos los cruces. Los **falsos positivos** incluyen toda cifra sin cruce y toda emisión anterior al cruce. Se comparó la identidad de cada error, sin compensar uno nuevo con otro eliminado. Las abstenciones se incluyen en el denominador de cobertura y se excluyen del error medio.

## Confirmación independiente de 73B

| Indicador | Referencia 71 | Comparador 72B | 73B |
|---|---:|---:|---:|
| Cifras válidas sobre 640 cruces | 39 | 39 | 41 |
| Cobertura | 6,09 % | 6,09 % | 6,41 % |
| Aciertos a menos de 0,50 s | 21 | 21 | 23 |
| Aciertos entre cifras válidas | 53,85 % | 53,85 % | 56,10 % |
| Aciertos sobre todos los cruces | 3,28 % | 3,28 % | 3,59 % |
| Error absoluto medio | 0,690 s | 0,690 s | 0,670 s |
| Percentil 90 del error | 1,638 s | 1,638 s | 1,619 s |
| Falsos en 1.280 controles ordinarios | 0 | 0 | 0 |
| Emisiones prematuras | 0 | 0 | 0 |
| Falsos en 1.024 perturbaciones de cámara | 7 | 7 | 7 |

Cada bloque independiente aportó un acierto. Los T90 de 6,343 y 7,177 s recibieron 6,514 y 6,769 s. El error medio de ambas adiciones fue 0,289 s. Ambas pertenecían a la primera escena, sin guante. El cambio de cobertura fue de 0,3125 puntos porcentuales. El intervalo percentil al 95 % con 5.000 remuestreos por mano va de 0 a 0,781 puntos. El del cambio de error va de −0,059 a 0 s. Ambos incluyen cero. Las reglas solo pueden añadir cifras. La ganancia es pequeña y no se ha demostrado que se repita fuera del simulador.

Las perturbaciones de cámara reutilizan 256 controles de 64 manos y se evalúan desde el lector 69 en ambos brazos. No se suman al denominador de controles independientes. Se conservaron cinco fallos en la imitación cromática y dos por pulso de luz local. No aparecieron falsos adicionales por movimiento ni deriva. Cero nuevos fallos observados no garantiza que el riesgo sea cero.

| Subgrupo | Cruces | Válidas de 71 → 73B | Aciertos de 71 → 73B |
|---|---:|---:|---:|
| 6 a menos de 7,5 s | 320 | 28 → 30 | 19 → 21 |
| 7,5 a 9,5 s | 320 | 11 → 11 | 2 → 2 |
| Desde 9 s, incluido arriba | 78 | 0 → 0 | 0 → 0 |
| Con guante | 312 | 18 → 18 | 11 → 11 |
| Sin guante | 328 | 21 → 23 | 10 → 12 |

De los 640 cruces, 39 ya tenían una medición. Entre las abstenciones, 431 no accedieron al nuevo lector. El primer filtro que falló fue señal débil en 340 casos, escasa evidencia previa en 70 y otros motivos en 21. De 170 que accedieron, 104 se descartaron por color residual, 24 por incertidumbre temporal y 40 por los demás criterios. Dos obtuvieron cifra. Los motivos no son diagnósticos de la causa física del fallo. Cambiar el orden de los filtros cambia su reparto.

## Segunda lectura a cobertura constante

En el protocolo separado de Reloj.md se compararon los tiempos sobre las decisiones que 71 ya había tomado. Se mantuvieron los originales menores de 5,5 s o sin registro compatible. La mediana de los dos relojes de las 33 redes se expresa en el origen de la medición anterior. La revisión dispone de la ventana completa y puede requerir cuadros posteriores a la emisión inicial. No se evaluó su latencia en el teléfono.

| Cohorte | Válidas | Aciertos antes → después | Error medio antes → después |
|---|---:|---:|---:|
| Primer examen de 72 | 30 | 19 → 25 | 0,504 → 0,239 s |
| Confirmación de 72B | 37 | 21 → 28 | 0,786 → 0,571 s |
| Examen de 73 | 28 | 17 → 18 | 0,571 → 0,503 s |
| Confirmación de 73B | 39 | 21 → 29 | 0,690 → 0,475 s |

En la confirmación, el error medio disminuyó 0,215 s, un 31,2 %. El intervalo al 95 % para la disminución fue de 0,114 a 0,316 s por remuestreo de manos. El percentil 90 del error bajó de 1,638 a 1,305 s. El reloj intermedio obtuvo 25 aciertos y 0,550 s de error. La lectura de 140 MP4 con decisión previa, incluidos falsos, coincidió con los lotes con diferencias inferiores a dos microsegundos. Eso verifica la ejecución numérica.

**Exploración posterior.** Combinar la segunda lectura y las dos cifras añadidas por 73B dio 31 aciertos de 41 cifras válidas y 0,466 s de error medio. Equivale a 31 de 640 cruces, un 4,84 %. En los 11 casos de 7,5 s o más se pasó de dos a siete aciertos, pero se subestimó el T90 en promedio 0,738 s. El peor ejemplo del visor se quedó en 4,59 s para 8,42 s reales del simulador. El límite de 5,5 s excluyó su revisión. Un control fijo de 7,5 s acertó 13 de 39 con error medio de 0,712 s. En 2.000 permutaciones de la columna de tiempos revisados entre videos válidos, la mediana del error medio fue 0,901 s. Estos controles describen asociación y no prueban causalidad. La combinación se decidió después de abrir los resultados. Necesita un examen propio antes de considerar su uso.

## Arquitecturas y falsación

Se entrenaron tres familias de 11 redes cada una. La primera usa memoria recurrente GRU, la segunda convoluciones dilatadas y la tercera atención temporal. Hay 5.064.444 parámetros en total. Cada video aporta 38 ventanas de 13 zonas y 24 canales derivados de RGB. Se incluyen datos de seguimiento, falange, centro y periferia, densidad óptica aproximada, señal reconstruida y visibilidad. La cámara sigue siendo RGB. Seis configuraciones procesan por separado la historia de cada zona antes de agregarla. Quince redes usan los canales auxiliares de la reconstrucción.

Fable 5.2 y Gemini Neon revisaron la representación anterior. Se probaron su propuesta común de conservar la historia por zona, canales auxiliares, tripletes que separan el rebote del cruce y un reloj causal. El entrenamiento incluyó 5.184 secuencias de 864 manos y la verificación 864 de otras 144. Se añadieron 384 y 64 tripletes respectivamente. Los recuentos de entradas con registro visible fueron 5.152 y 851. Cada red se seleccionó por pérdida de verificación. Los 89.100 pasos de tamaño 96 sumaron 8.553.600 presentaciones, con repeticiones.

Para comparar representación, se pidió ordenar una recuperación y una detención de la misma escena con las puntuaciones medias de cada conjunto. En el primer examen se acertaron 546 de 636 pares legibles frente a 529 de 72. La diferencia fue de 2,67 puntos porcentuales con intervalo de −0,16 a 5,51. Al repetir el análisis en la confirmación se acertaron 546 de 637 frente a 522, diferencia de 3,77 puntos con intervalo de 0,94 a 6,77. El orden relativo entre dos videos no equivale a medir el T90 de uno solo. En el primer examen, usar de manera aislada el cruce de la curva recurrente en dos ventanas sucesivas produjo 642 falsos en 1.280 controles.

El candidato 73 se cerró antes del primer examen y añadió cinco falsos en tres manos de series previas. Se descartó. Uno provenía de la regresión histórica, otro de una detención en la confirmación de 72B y tres de perturbaciones ópticas. 73B endurece la estabilidad de la distribución temporal y la resistencia a variaciones de luz, y reduce parte del requisito cromático. Sus reglas y límites se cerraron antes de la nueva confirmación. Los resultados en las series que motivaron el cambio son retrospectivos.

| Regresión de 73B | Válidas de 71 → 73B | Aciertos de 71 → 73B | Falsos nuevos |
|---|---:|---:|---:|
| 16 series históricas | 397 → 404 | 245 → 252 | 0 |
| Primer examen de 72 | 30 → 31 | 19 → 20 | 0 |
| Confirmación de 72B | 37 → 38 | 21 → 22 | 0 |
| Examen de 73 | 28 → 30 | 17 → 19 | 0 |

Se auditaron 24.352 filas de evaluación incluyendo desafíos repetidos. Se repitieron desde MP4 las nueve propuestas nuevas de 73 o 73B en las cuatro cohortes recientes sin perturbación. En tres casos añadidos por 73B se pudo quitar solo el rebote de color. Una medición cambió 0,016 s y dos dejaron de emitirse, incluida una de las dos incorporaciones de la confirmación. El modelo sigue dependiendo de información posterior al cruce.

## Qué probar a continuación

La primera prioridad es estimar el tiempo con historias locales y una segunda lectura cuando un reloj muy corto discrepa de la curva observada. Para detectar un sesgo por el rango de entrenamiento, el siguiente examen debe mezclar duraciones rápidas y lentas sin informar al lector del intervalo simulado. Evaluar después las abstenciones por señal débil con pares en que se intercambie la trayectoria del tejido y se conserve la cámara. Incluir luz alineada con la recuperación, guantes, controles de detención sin rebote y distintas cantidades de video posterior. Separar la evaluación en grabaciones reales autorizadas por sujeto y cámara.

## Google Cloud y recursos

Se completaron 33 entrenamientos en Cloud Run, 12 con RTX PRO 6000 Blackwell y 21 con L4. El máximo medido fue de nueve GPU entrenando al mismo tiempo durante 49,3 s acumulados. Los intervalos de entrenamiento abarcaron 570,0 s entre primer inicio y último fin y sumaron 1.612 segundos de GPU. La mediana fue de 101 pasos/s en las RTX y 43 en las L4. Se asignaron distintas redes a cada tipo de GPU y estas tasas no son un ensayo de velocidad con idéntica carga.

Se solicitó capacidad adicional en tres regiones de Vertex AI. Los nodos de ocho A100 requerían 96 CPU frente a las 42 disponibles por región. Al reducir las solicitudes, el primer nodo falló al comprobar CUDA y se cancelaron los cinco restantes. Ningún peso provino de Vertex. Se reasignó el trabajo a Cloud Run. Se eliminaron las tareas y recursos temporales y se verificó la restauración de permisos y servicios. La cifra de simultaneidad mide redes que entrenaron, sin incluir recursos solicitados o en espera.

Con los tiempos del cliente, incluidos períodos de espera, las tarifas de [Cloud Run](https://cloud.google.com/run/pricing) y [Cloud Build](https://cloud.google.com/build/pricing) dan una estimación parcial de USD 2,83. Se usaron USD 0,00088522 y 0,00029070 por segundo de tarea según configuración, y USD 0,006 por minuto de compilación. Incluye una estimación de CPU y memoria de las tareas. Excluye Vertex, almacenamiento, transferencia, créditos e impuestos. Los intervalos de Vertex suman 0,449 horas de GPU desde el inicio registrado y 1,033 si se cuenta desde la solicitud. Se desconoce el tiempo efectivamente facturado. No se verificaron el cargo neto ni el saldo de créditos. Nube.json conserva tiempos, configuración y estado de cierre.

## Cómo revisar el experimento

El visor Capilar-73.html del paquete abre sin conexión. El control «Redes GRU» dibuja la mediana de la curva auxiliar recurrente. Los T90 de las tarjetas se calculan con el lector completo. Para las comparaciones independientes, elegir «Confirmación de 73B». La primera película muestra un acierto y la segunda pareja, un fallo heredado.

En el repositorio, los criterios están en Plan.md, Seleccion.md, PlanB.md y Reloj.md. Los archivos Politica.json y PoliticaB.json guardan huellas de código y pesos. En Confirmacion.json la clave interna 73 corresponde a 73B, como indica el campo columns. Resultados.json contiene la primera regla. Los CSV distinguen ambas explícitamente. Las columnas de tiempo se expresan en segundos.

Desde Research/Trayectorias73, con el entorno Python del laboratorio, los módulos de las rondas anteriores y los bancos locales instalados, se pueden repetir las verificaciones siguientes. No se requiere Google Cloud para la inferencia. Los pesos están en pesos/. Los MP4 completos y las tablas sensoriales intermedias permanecen fuera de Git.

```sh
. ./entorno.sh
python -c 'from politica_b73 import verify; verify()'
python evaluar73.py
python evaluar_b73.py
python acceso73.py
python reloj73.py
python revisar73.py
python integracion73.py
python relectura73.py
python contraste73.py --confirmacion
python informe73.py --previa
python informe73.py --caso
python informe73.py
```

Para reconstruir los dos bloques de confirmación a partir del generador se usan las semillas y los filtros ya cerrados. La orden tablas requiere que existan los bancos previos de 72 y el directorio build/r73/tablas.

```sh
. ./entorno.sh
for BLOQUE73 in repite repite2
do
    export BLOQUE73
    for etapa in pintar observar base luces lectores tablas
    do
        python confirma73.py "$etapa" || exit 1
    done
done
```

El conjunto de entrenamiento procede de banco73.py y datos73.py. La función train de entrenar73.py recibe el índice de red de 0 a 32 y las secuencias con sus objetivos. El entrenamiento en la nube necesita un entorno CUDA con los permisos de recursos propios. El informe y las pruebas locales no crean servicios ni activan facturación.
