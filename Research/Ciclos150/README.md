# Capilar 150–154 · Cuánto cambia el relleno al guardar el video

[Abrir el laboratorio interactivo](Panel.html) · [Resultados por duración, cámara y guantes](Tablas.md) · [Método](Metodo.md) · [Prueba de captura del iPhone](captura/README.md)

**La mejor pista de esta ronda es conservar la señal antes de comprimir.** En los mismos 96 rellenos lentos, pasar del H.264 más comprimido al RGB sin pérdidas permitió obtener 18 cifras en lugar de 8. Los aciertos con menos de medio segundo de error pasaron de 7 a 16. Esta comparación se hizo con imágenes simuladas de 8 bits. Falta repetirla en una cámara de iPhone.

**Decisión de versión.** El 154 sigue en investigación. En el examen principal entregó siete cifras válidas menos que el 85. En el reto lento aumentaron el error medio y el número de errores de un segundo o más respecto del 85, y cayó la proporción de aciertos entre las cifras emitidas. Se conserva el 85 como referencia experimental y el motor habitual de la app se mantiene intacto. [Criterios originales](Protocolo.md) · [Ajuste antes de abrir el examen](r153/Enmienda.md) · [Dictamen](r155/Dictamen.json).

## Resultado en 240 manos nuevas del simulador

1.920 videos originales, 864 recuperaciones, 1.056 controles. Se obtuvieron 1.897 perfiles. Las 23 tomas sin seguimiento siguen en los denominadores. Se considera acierto un error absoluto estrictamente menor de 0,50 s. La precisión temporal y el error medio absoluto se calculan entre las cifras válidas. Los falsos incluyen cualquier anuncio en un control o anterior al cruce simulado.

| Lector | Cobertura | Aciertos y precisión | Error medio | Errores ≥1 s | Falsos |
|---|---:|---:|---:|---:|---:|
| 85 | 161/864 · 18,6 % | 131/161 · 81,4 % | 0,304 s | 6 | 1 |
| 136 | 203/864 · 23,5 % | 171/203 · 84,2 % | 0,292 s | 8 | 1 |
| 148 | 144/864 · 16,7 % | 120/144 · 83,3 % | 0,280 s | 2 | 0 |
| 148-R | 156/864 · 18,1 % | 129/156 · 82,7 % | 0,281 s | 3 | 0 |
| **154** | **155/864 · 17,9 %** | **132/155 · 85,2 %** | **0,267 s** | **3** | **0** |

La mezcla de bancos da más peso a las manos con más videos. Es una descripción experimental y no representa prevalencia clínica. El rendimiento sobre todas las recuperaciones es 132/864, un 15,3 %. Frente al 148, el intervalo descriptivo del 95 % de la diferencia de cobertura fue de +0,45 a +2,24 puntos porcentuales. El de precisión fue de −2,39 a +5,84. Frente al 148-R, el intervalo de cobertura va de −0,57 a +0,23 puntos y el del error medio de −0,035 a +0,003 s. Es prematuro declarar superioridad general. [Detalle y remuestreo por mano](r155/Errores.json).

| Prueba | Cobertura 154 | Aciertos | Error medio | Falsos |
|---|---:|---:|---:|---:|
| [Principal](r155/Lecturas.csv) | 97/384 | 83 | 0,275 s | 0/576 |
| [Deriva de color](r155/LecturasDeriva.csv) | 14/96 | 11 | 0,238 s | 0/96 |
| [6 a menos de 8 s, luz y movimiento](r155/LecturasEstres.csv) | 44/384 | 38 | 0,258 s | 0/384 |

Entre los lentos del reto, el 148 dio 34 cifras con 31 aciertos. El 148-R dio 44 con 38 aciertos y 0,279 s de error medio. El 85 dio 41 con 37 aciertos y 0,240 s de error medio. En el pequeño estrato de 6 a menos de 8 s del banco principal, tanto 85 como 154 emitieron 6 cifras de 64, con 2 y 4 aciertos respectivamente.

## Experimento 150 · Las mismas 96 parejas, cuatro formatos

Cada mano aporta una recuperación entre 6 y 8 s y un control en la misma condición. Son 192 videos del reto y 576 recodificaciones. Las copias no aumentan el número de manos. Se verifica el RGB sin pérdidas píxel por píxel. El HEVC se codificó a 10 bits desde RGB de 8 bits.

| Formato | Error RGB por canal | Cobertura | Aciertos | Error T90 | Falsos |
|---|---:|---:|---:|---:|---:|
| H.264 CRF 27 | 2,795 | 8/96 | 7/8 | 0,211 s | 0/96 |
| H.264 CRF 18 | 2,563 | 13/96 | 11/13 | 0,258 s | 0/96 |
| HEVC CRF 22 | 2,754 | 13/96 | 11/13 | 0,193 s | 0/96 |
| RGB sin pérdidas | 0 | 18/96 | 16/18 | 0,213 s | 0/96 |

El RGB conservó las ocho emisiones originales y añadió diez. La diferencia de cobertura fue +10,4 puntos, con intervalo por manos de +5,2 a +16,7. El error medio de T90 se calcula sobre grupos diferentes. En las ocho cifras comunes, las fechas difirieron 0,106 s en promedio. Una imagen más fiel no asegura una mejor fecha en cada caso. [Comparación](r150/Comparacion.json) · [Exclusiones](r150/Exclusiones.json).

### ¿Cambió el color o la localización?

En un análisis posterior de 94 recuperaciones y 94 controles con seguimiento en los cuatro archivos, se sustituyó una parte del procesamiento por vez. Se contó cuántas confirmaciones sobrevivían.

| Intervención | H.264 CRF 27 | H.264 CRF 18 | HEVC |
|---|---:|---:|---:|
| RGB sin pérdidas de partida | 17 | 17 | 17 |
| Cambiar píxeles manteniendo posiciones, tiempos y voto 136 del RGB | 14 | 15 | 15 |
| Permitir seguimiento propio manteniendo el voto 136 del RGB | 10 | 14 | 14 |
| Recalcular también el 136 en el archivo | 8 | 12 | 12 |

La pérdida aparece tanto al cambiar el color como al recalcular el seguimiento y la corroboración. Hay entradas y salidas entre pasos. El orden influye y las diferencias netas no se pueden atribuir como causas independientes. El cambio máximo en el inicio fue de un fotograma en las 188 tomas comunes. Se mantuvieron cero falsos en este contraste. [Datos](r150/Ruta.json) · [Procedimiento](ruta150.py).

## 151 · En el iPhone

La nueva opción **Prueba de cámara · Sin T90** mide 13 zonas del mismo búfer antes de codificarlo y tras decodificar el MOV local temporal. Se comparan sus tiempos reales. El búfer directo ya incluye procesamiento de la cámara. La pantalla habitual conserva su funcionamiento. No se activó ninguna cámara física ni se instaló una versión en el teléfono.

Con un patrón sintético de Mac a 1080p, pasar de 4 a 12 Mb/s redujo el error RGB medio un 30,7 %. La variación del error de rojo menos verde en la peor zona solo bajó un 1,7 %. Incluso en una imagen congelada durante 40 s se observó un recorrido central de 0,750 niveles. Los dos controles largos recuperaron sus 1.200 cuadros sin desfase. Estas pruebas miden color y tiempo del archivo. No establecen cuántos falsos T90 tendría un iPhone. [Procedimiento y pruebas](captura/README.md).

## 152–154 · Qué funcionó y qué sigue sin resolverse

- **Contraste y redundancia.** Se entrenaron 12 redes en cuatro familias. El sustractor diferencial resiste la luz aditiva común en los descriptores, pero siguió dando por bueno un control histórico fallido. Comprobar la contradicción tras eliminar la tendencia y exigir respaldo del 136 corrigió ese ejemplo de desarrollo. [Regresión](r153/Regresion.json). En los nuevos videos la perturbación de cuantización en entrenamiento no produjo una reducción uniforme del error de residuo. [Comparación por rama](r155/Optica.json).
- **Abstenciones.** Entre 709 recuperaciones sin cifra, en 291 el modelo no constató el 90 % en las tres ventanas finales. Faltó persistencia o acuerdo en 214, margen frente a controles en 193, seguimiento en 9 y hubo contradicción en 2. Estos son motivos del algoritmo. Por diseño, en todas esas escenas sí había recuperación.
- **Tiempo.** En 29 de las 384 parejas lentas la imagen del control todavía era indistinguible de la recuperación al T90. Medio segundo después quedaba una. [Análisis del reto](reto/README.md). Esperar a observar evidencia posterior tiene valor incluso al fechar retrospectivamente.
- **Errores grandes.** En dos tomas con movimiento, las duraciones reales de 6,66 y 6,54 s se estimaron en 5,61 y 5,37 s. La rama diferencial aislada daba 6,31 y 6,52 s. Usarla siempre empeoraría el resultado en las mismas 44 tomas, de 0,258 a 0,400 s de error medio. El tercer error correspondió a un rebote de 6,94 s estimado en 8,01 s. [Fechas por motor](r155/Contraste.json).

### La iluminación todavía limita la cobertura

Las ramas diferenciales cambiaron menos de 0,000003 en sus puntuaciones ante una deriva aditiva común. El lector completo pasó de 44 confirmaciones a 21 o 64 al invertir el signo de esa deriva. Al afectar solo el halo, solo la falange o simular una variación no lineal, emitió 49, 50 y 18 respectivamente. No hubo falsos en estos ensayos. Se mantuvo fijo el voto original del 136. [Pruebas sobre descriptores](r155/Intervenciones.json).

**Siguiente experimento recomendado.** Registrar simultáneamente el perfil de color directo y el MOV en un iPhone físico con un patrón de color de amplitud conocida. Comparar primero la misma geometría y los mismos tiempos, y luego volver a estimarlos desde el MOV. Una segunda línea es decidir cuándo corregir el reloj ante movimiento usando manos nuevas. Las tres tomas identificadas aquí sirven como ejemplos de desarrollo.

## Reproducción y alcance

Las 6 NVIDIA L4 completaron 54.000 pasos. Se estiman USD 0,74 con esperas y USD 19,85 acumulados sobre el límite de USD 100. Son estimaciones, pendientes de facturación. Se retiraron los recursos temporales y se verificó la restauración de permisos y servicios. [Auditoría](nube/README.md) · [Registro](Nube.json).

Las 336 relecturas individuales desde MP4, incluidas las 155 emisiones del 154, reprodujeron las decisiones por lote con una diferencia máxima inferior a 0,000001 s. [Relecturas](r155/Relectura.json).

El experimento y la aplicación pertenecen al repositorio Capilar. El ZIP incluye los resultados, pesos, fuentes de estos ciclos y cambios de iPhone. Desde el paquete se pueden auditar las tablas con Python estándar y abrir el panel sin conexión. Para volver a procesar videos se necesita también el código y los motores anteriores del repositorio. [Reproducción](Reproducir.md).

Este estudio comparte el simulador entre entrenamiento y examen. No valida resultados en pacientes, no compara el rendimiento con humanos y no justifica cambiar decisiones clínicas.
