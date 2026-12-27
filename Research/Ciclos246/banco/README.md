# Examen independiente 251

El banco conserva los tres grupos del examen 245 y cambia las 240 manos simuladas. Una misma mano aporta varias películas emparejadas para observar el efecto de intervenir en el tejido, la iluminación y el movimiento. La mano es la unidad independiente del análisis.

| Grupo | Semillas | Manos | Recuperaciones | De 6 a menos de 8 s | Controles |
|---|---|---:|---:|---:|---:|
| Principal 173 | 16100001–16100048 y 16100101–16100148 | 96 | 384 | 64 | 576 |
| Deriva | 16200001–16200048 | 48 | 96 | 32 | 96 |
| Reto lento | 16300001–16300096 | 96 | 384 | 384 | 384 |
| Total | | 240 | 864 | 480 | 1.056 |

El denominador de cobertura incluye las 864 recuperaciones, incluso si alguna carece de perfil por pérdida de seguimiento. Los controles se mantienen fuera de ese denominador. Este directorio prepara y verifica los datos sin evaluar al candidato.

## Reproducción

Desde esta carpeta, con el entorno Python 3.12 y los bancos históricos de Capilar disponibles localmente, ejecutar `nice -n 4 bash repetir.sh`. Las 1.920 películas y referencias quedan en `build/ciclos246/banco`. Cada fila de `Lecturas.json` apunta mediante `idx` a la posición correspondiente en `build/ciclos246/previo173.npz`, `previoderiva.npz` o `previoestres.npz`. Una fila sin perfil se conserva con `idx` nulo.

El generador trabaja en paralelo con siete procesos para el grupo principal, dos para la deriva y cinco para el reto. Otros dos procesos registran los bordes. Se reutilizan los módulos de los exámenes 239 y 245 con las nuevas semillas y directorios de salida. El procesador de referencia del reto se carga en un proceso independiente que comprueba sus rutas antes de iniciar la reconstrucción de las 13 zonas a iluminación fija.

Antes de probar un lector se cotejan los tipos, dimensiones, orden de claves y valores de las matrices con el contrato del 245. El control reconstruye el atlas en lotes de 17 observaciones frente a los 48 del generador y exige igualdad exacta. Se preservan las huellas de los archivos completos y de los 92 canales observados. El protocolo incluye 13 pruebas unitarias de entradas, identidad, marcas de tiempo y control de empates.

## Separación

El historial previo al 251 contiene 12.194 semillas, 92.253 claves y 92.912 huellas de archivos distintos. Una clave puede admitir varias codificaciones en bancos antiguos. Dos claves de la misma mano pueden haber originado archivos idénticos. Por ello se comprueba que las tres colecciones sean independientes del 251. El cotejo incluye los manifiestos congelados del 245, sus 1.920 MP4 y los 576 de la extensión del 239.

El auditor de imágenes comprueba también el primer fotograma ya decodificado de cada película de los exámenes 239, su extensión, 245 y 251 a la resolución de entrada del rastreador, 48 × 80. Se requiere igualdad exacta dentro de cada mano y separación entre manos. Verifica el origen del reloj y el último fotograma según los metadatos del archivo. El intervalo de 10 s tras la retirada corresponde a la duración programada de la observación.

## Cuándo dos casos son indistinguibles

`parejas251.py` compara cada recuperación con todos los controles de la misma mano simulada. Son 2.304 comparaciones en el grupo principal, 192 en deriva y 1.536 en el reto. Algunas comparaciones incluyen intervenciones diferentes, por lo que no constituyen 4.032 pruebas independientes ni permiten atribuir una diferencia a una sola intervención.

El informe `Parejas.json` identifica cada coincidencia por semilla, posición de la recuperación y posición del control. `mp4` compara huellas de los archivos. `track` compara tanto el instante de retirada detectado como los 150 puntos registrados en reposo y 38 ventanas. `atlas` compara los 192 descriptores de cada ventana. `allNumeric` incluye los 23 campos numéricos de la matriz de entrada y excluye las claves de identificación. Los tres últimos análisis se hacen únicamente si ambas secuencias tienen un perfil utilizable. Las ausencias no se consideran coincidencias.

Si una recuperación y una detención producen los mismos datos observables, una regla determinista limitada a esos datos dará la misma respuesta a ambas. La existencia de alguna diferencia numérica tampoco garantiza que baste para una decisión correcta. Estas comprobaciones técnicas se limitan a las familias simuladas.

## Integridad del 251

Los 1.920 MP4 tienen huellas distintas y están separados del historial. Se encontraron 784 primeras imágenes diferentes en 6.336 videos del 239, su extensión, el 245 y el 251. Cada imagen correspondió a una única mano y se repitió dentro de sus variantes. Esta prueba de igualdad exacta no descarta parecidos entre simulaciones.

| Grupo | Perfiles en recuperaciones | Perfiles de 6 a menos de 8 s | Perfiles en controles | Total de perfiles |
|---|---:|---:|---:|---:|
| Principal | 380 / 384 | 62 / 64 | 568 / 576 | 948 / 960 |
| Deriva | 94 / 96 | 30 / 32 | 94 / 96 | 188 / 192 |
| Reto lento | 383 / 384 | 383 / 384 | 383 / 384 | 766 / 768 |
| Total | 857 / 864 | 475 / 480 | 1.045 / 1.056 | 1.902 / 1.920 |

De las 4.032 comparaciones entre una recuperación y un control de la misma mano, 3.989 disponían de ambos perfiles. Ninguna de estas 3.989 comparaciones mostró igualdad exacta en el seguimiento con origen temporal, el atlas o el conjunto de campos numéricos. Los 18 videos sin perfil permanecen en los manifiestos. La disponibilidad de entradas no establece la precisión ni la cobertura de un lector.

La [confirmación independiente](Confirmacion.md) se conserva por separado.
