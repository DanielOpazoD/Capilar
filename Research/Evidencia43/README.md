# Capilar 43 · Distinguir recuperación y tiempo transcurrido

**Decisión del 16 de diciembre de 2026.** Se conserva 41C como referencia del laboratorio. En los 1.248 videos de evaluación, 43 evitó seis falsos cierres y no añadió ninguno. También perdió 16 mediciones válidas, incorporó cinco y terminó con cuatro aciertos menos. Las dos variantes posteriores tampoco demostraron una mejora simultánea. Se mantienen fuera de las aplicaciones de iPhone y Mac.

Se midió el T90 desde el primer movimiento de retirada hasta que la misma región del pulpejo recupera el 90 % del cambio de color simulado. Se excluye el dedo que presiona mediante el seguimiento heredado. La posición de contacto, la escala y el inicio deben concordar entre visitas. Este criterio puede equivocarse y el simulador no demuestra que siempre se identifique el dedo correcto en una grabación real. El reposo previo solo puede vetar. La primera cifra queda fija. No se utilizó el video personal ni la reserva 2.1.5.

## Comparación de los dos lectores fijos

| Resultado en 408 manos simuladas | 41C | 43 |
|---|---:|---:|
| Cifras válidas sobre 660 cruces | 81 (12,3 %) | 70 (10,6 %) |
| Error absoluto menor de 0,50 s | 25 | 21 |
| Error de un segundo o más | 36 | 32 |
| Error absoluto medio entre las válidas | 1,249 s | 1,237 s |
| Mediana del error absoluto | 0,936 s | 0,846 s |
| Cifras en 588 videos sin cruce | 10 (1,70 %) | 6 (1,02 %) |
| Cifras prematuras en 660 videos con cruce | 2 | 0 |
| Total de cierres falsos | 12 | 6 |
| Videos con algún estado «terminado» falso, incluso sin cifra | 22 | 9 |

Un cierre válido requiere que la recuperación ya haya cruzado el 90 % cuando se emite la cifra. Puede haber un error grande en el T90 estimado. Los seis falsos cierres de 43 corresponden a un video detenido al 85 %, dos al 88 % y tres al 89 %. En los 180 controles sin blanqueamiento y los 48 controles de meseta gradual no hubo cifras falsas. Los 48 controles suaves tuvieron cinco estados falsos con 41C y uno con 43.

En las 65 tomas con medición válida común, el error medio pasó de 1,292 a 1,279 s, con 17 y 19 aciertos. Al remuestrear 5.000 veces por mano, el intervalo descriptivo del 95 % para el cambio del error fue de −0,085 a +0,056 s. Para cobertura fue de −3,13 a −0,30 puntos porcentuales. La diferencia de cierres falsos por archivo fue de −0,48 puntos, con intervalo de −1,04 a −0,08. Los seis cierres evitados provienen del primer examen. Las dos tandas siguientes empataron en falsos cierres entre 41C y 43. La pequeña diferencia del error medio no demuestra una ganancia de precisión.

## Tiempo adicional y recuperación lenta

| Subgrupo y tiempo adicional permitido | 41C válidas / aciertos | 43 válidas / aciertos |
|---|---:|---:|
| 660 cruces, hasta 1 s | 0 / 0 | 0 / 0 |
| 660 cruces, hasta 3 s | 7 / 2 | 7 / 1 |
| 660 cruces, hasta 4,5 s | 17 / 5 | 16 / 5 |
| 660 cruces, hasta 10 s | 60 / 18 | 56 / 19 |
| 474 cruces de más de 10 s, hasta 4,5 s | 14 / 4 | 13 / 4 |
| 474 cruces de más de 10 s, video completo | 37 / 9 | 38 / 10 |
| 186 cruces de hasta 10 s, video completo | 44 / 16 | 32 / 11 |

El límite se aplica a la confirmación respecto al T90 verdadero, sin dar ese tiempo al lector. No hay una visita antes del segundo 7 de archivo. El instante de la retirada se estima por separado. Para muchos cruces breves esa primera visita llega tarde. Las bandas de la versión 43 se calcularon en 31 manos históricas con medición válida. En la evaluación incluyeron la verdad en 67 de 70 válidas, con anchura mediana de 7,16 s. La incertidumbre sigue siendo considerable. Las bandas heredadas de las extensiones son exploratorias.

## Evidencia que separa color y reloj

- **Nivel por muestra.** Se entrenaron tres redes con 3.922 trayectorias de 1.676 manos, incluidas 631 trayectorias generadas a partir de 432 MP4 nuevos de formación. Cada muestra tiene 79 valores ópticos y su diferencia frente a una referencia fija tomada entre 0,65 y 1,65 s después de la retirada. Se excluyeron calidad de seguimiento, coordenadas, duración y posición. La señal puede contener indicios indirectos de tiempo.
- **Cambio entre ventanas.** Fable 5.2, consultado con esfuerzo máximo, propuso estimar la variación en una misma vista y conservar las dudas de visitas anteriores. La implementación usa 347.920 pares de ventanas de cinco instantes y aprende el cambio de déficit conocido por el simulador. Al intercambiar las ventanas se invierte exactamente el signo. El tiempo interviene al localizar el cruce y comprobar la persistencia. La red de cambio nunca recibe el desfase de las ventanas.
- **Ajuste óptico.** Gemini Neon propuso perfilar distintas formas de relajación con una asíntota libre, controlar la deriva de la falange y añadir mesetas suaves. El ajuste integral aportó señales auxiliares para la corrección robusta del reloj. Como lector autónomo dio 17 falsos cierres sobre 1.780 videos históricos en la exploración. Se descartó ese uso. El reloj de 43 utiliza las predicciones heredadas y una corrección de hasta 1,5 s, ajustada con particiones por mano.
- **Prueba de repetición.** Tras congelar todos los datos de la cámara y repetir ocho segundos idénticos, 41C cruzó el 90 % en 13 de 162 pruebas evaluables y 43 en ninguna. Son cruces del lector de nivel. Un cierre automático precisa comprobaciones adicionales. Una deriva artificial únicamente en la falange alteró el nivel medio de 43 en 26,3 puntos porcentuales, lo que señala una vulnerabilidad espacial.
- **Prueba con cámara en movimiento.** Se compararon las dos ramas en la última visita regular común entre el cruce continuo y 4,5 s después. Hubo 131 pares evaluables de 180. El déficit fue mayor en la rama detenida en 108 pares para 41C y 113 para 43. La clasificación de ambas ramas a cada lado del umbral pasó de 44 a 38. Ordenar mejor dos señales todavía deja errores de nivel absoluto.
- **Cambio ficticio durante la pausa.** En 160 tomas congeladas, la pendiente media del incremento estimado respecto al desfase fue +0,00155/s, con intervalo de 0,00122 a 0,00193. Superó el margen de ±0,001/s planteado por Fable. La resta simple entre pulpejo y falange dio +0,01421/s. En 83 tomas reanudadas se recuperó el 82,1 % de la suma de incrementos reales observables y el error medio de cambio fue de 2,91 puntos, frente a 16,15 de la resta simple. En visitas sucesivas con nueva localización anatómica, el déficit de 43 siguió disminuyendo durante la meseta en promedio 0,192 puntos por segundo, frente a 0,132 en 41C.

## Separación de los ensayos

| Prueba | Lector | Válidas | Aciertos | Error medio | Cierres falsos |
|---|---|---:|---:|---:|---:|
| 600 MP4, 330 cruces | 41C | 46 | 8 | 1,490 s | 7 |
| | 43 | 40 | 9 | 1,419 s | 1 |
| | 43V, veto estricto | 37 | 9 | 1,391 s | 1 |
| | 43P, cambio intercambiado | 38 | 9 | 1,456 s | 1 |
| 300 MP4, 165 cruces | 41C | 23 | 12 | 0,869 s | 3 |
| | 43 | 18 | 7 | 0,862 s | 3 |
| | 43+ | 22 | 10 | 1,047 s | 3 |
| Últimos 300 MP4, 165 cruces | 41C | 12 | 5 | 1,054 s | 2 |
| | 43 | 12 | 5 | 1,196 s | 2 |
| | 43+ | 13 | 4 | 1,327 s | 1 |
| | 43A | 12 | 4 | 1,251 s | 1 |

El [primer plan](Plan.md), la [réplica](Replica.md) y la [confirmación](Confirmacion.md) se fijaron por separado. Cada extensión solo tiene resultados independientes después de su fijación. El intercambio de trayectorias de cambio en 43P redujo dos cifras sin perder aciertos. No quedó demostrado que la mejora de representación aporte más aciertos que ese control. El primer examen se usó después como desarrollo de 43+ y la réplica como desarrollo de 43A. Las nuevas manos proceden del mismo sistema de renderizado, con escenarios extremos sobrerrepresentados. Las frecuencias no estiman el rendimiento en personas.

Los 540 pares compartieron 215.481 fotogramas y las decisiones comparadas antes de separarse. Se releyeron desde MP4 193 emisiones de las ramas auditadas, incluidas las falsas. Todas coincidieron con el cálculo por lotes, el recorte físico al instante de decisión y la sustitución de la cola por blanco. Se verificaron 41C y 43 en el primer examen, también 43+ en la réplica y 41C y 43A en la confirmación.

## Uso local

Desde esta carpeta, con el entorno local y los pesos históricos disponibles, ejecutar en Bash

```bash
./verificar.sh
. ./entorno.sh
"$p" analizar43.py "$work/examen/clips/8053e64f294dc6439ead48f1.mp4" --texto
```

`./reproducir.sh` repite las evaluaciones a partir de los pesos registrados y reutiliza los bancos locales. El panel y el CSV se escriben en `outputs/Capilar-43` junto al repositorio. Los pesos, los MP4 y los archivos históricos de trabajo permanecen en `build` y no se distribuyen con Git. Una clonación por sí sola permite consultar [los resultados](datos/Resultados43.json) y el código. La reproducción completa necesita los artefactos locales y FFmpeg. El entrenamiento original siguió el orden `banco43.py escuela`, `entrenar43.py`, `incremento43.py`, preparación de las vistas históricas, `ajustar43.py --sellar`. Los archivos de firmas impiden mezclar una reejecución de entrenamiento con este examen.

La siguiente pregunta es cuánto de la variación residual desaparece al mantener fija la referencia espacial de la falange a través de las visitas. Conviene comprobarlo con videos reales autorizados y tiempos de referencia independientes antes de trasladar la lógica al teléfono.
