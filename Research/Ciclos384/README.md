# Capilar 384–388 · Del color a la decisión de medir

[Abrir el laboratorio](Capilar388.html) · [Protocolo](Plan.md) · [Decisión antes de la prueba](Decision387.md) · [Resultados](Resultados388.json) · [Cada intento](Evaluacion388.csv) · [Alertas](Alertas388.csv) · [Cómo reproducir](Reproducir.md)

**Conservamos 376 como base experimental.** En el intervalo prioritario de 6 a menos de 8 s, 388 entregó tres cifras más que 376, perdió un acierto y aumentó el error medio. Hubo dos falsas alarmas menos en los controles, sin incorporar ninguna frente a 376 ni a 382. No se alcanzó el objetivo de mejorar simultáneamente precisión, cobertura y seguridad. El modelo sigue como experimento local. La app, su resultado principal y la reserva 2.1.5 permanecieron intactos. No hay validación clínica.

## Resultado en los 840 intentos independientes del desarrollo

Se generaron 840 MP4 distintos en 140 manos simuladas sin solapamiento de semillas, identificadores ni huellas con los 6.944 intentos anteriores. Las repeticiones de una misma mano están correlacionadas. Se incluyeron 420 recuperaciones, 260 detenciones y 160 controles sin recuperación. Se conservan las abstenciones en los denominadores.

| Indicador en las mismas películas | 376 | 382 | 388 |
|---|---:|---:|---:|
| Cifras después del cruce, de 420 | 75 | 78 | 74 |
| Cobertura puntual | 17,9 % | 18,6 % | 17,6 % |
| Aciertos puntuales | 39 | 44 | 38 |
| Aciertos entre cifras | 52,0 % | 56,4 % | 51,4 % |
| Error absoluto medio entre cifras | 0,721 s | 0,664 s | 0,652 s |
| Respuestas útiles, incluidas categorías correctas | 44 | 49 | 43 |
| Falsos positivos entre 420 controles | 8 | 9 | 6 |
| Confirmaciones anteriores al cruce | 0 | 0 | 0 |
| Subestimaciones en 166 recuperaciones de al menos 8 s | 14 | 10 | 9 |

La cifra interna cuenta como acierto si hubo cruce, el error absoluto es inferior a 0,5 s y la categoría respecto a 8 s es correcta. El reloj parte de la primera retirada. Una clase prolongada correcta también es una respuesta útil aunque no se comunique el tiempo exacto. Los controles carecen de T90 y se puntúan por separado. Las anticipaciones se definen por la hora de comprobación y no por el valor estimado. Una lectura retrospectiva puede subestimar el T90 aunque se haya emitido tras el cruce.

| Intervalo de T90 | Intentos | Cifras 376 → 382 → 388 | Aciertos 376 → 382 → 388 | Error medio 376 → 382 → 388 |
|---|---:|---:|---:|---:|
| Menos de 6 s | 64 | 26 → 27 → 27 | 17 → 20 → 17 | 0,622 → 0,485 → 0,549 s |
| 6 a menos de 8 s | 190 | 34 → 40 → 37 | 21 → 23 → 20 | 0,543 → 0,657 → 0,637 s |
| Desde 6 s, incluido el tramo anterior | 356 | 49 → 51 → 47 | 22 → 24 → 21 | 0,774 → 0,759 → 0,711 s |

De 166 recuperaciones de 8 s o más, 388 reconoció seis, subestimó nueve y se abstuvo en 151. Una de las seis conservaba un tiempo interno además de la categoría. El lector no permite concluir que toda abstención prolongada sea una recuperación de ≥8 s. El simulador incluye detenciones sin cruce.

## Cuánto explica la selección de videos

En las 67 cifras comunes a 376 y 388 de todas las duraciones, el error medio cambió de 0,590 a 0,588 s. Buena parte de la caída de 0,721 a 0,652 s de la tabla se debe al cambio de videos medidos. En las 32 cifras comunes del tramo 6–8 s empeoró de 0,464 a 0,487 s. Para ese tramo, el remuestreo exploratorio de 79 manos con 10.000 repeticiones dio intervalos del 95 % de −3 a +11 cifras, −4 a +2 aciertos y −0,183 a +0,376 s de cambio de error. Una mano ganó aciertos y dos los perdieron.

La prueba principal predefinida incluye las dos primeras series. La de estrés se mantiene separada para la promoción.

| Serie | Manos | Cifras ≥6 s, 376 → 388 | Aciertos puntuales | Error medio | Alarmas en controles |
|---|---:|---:|---:|---:|---:|
| Primera | 20 | 19 → 19 | 12 → 12 | 0,441 → 0,396 s | 2 → 2 |
| Réplica | 20 | 10 → 11 | 0 → 0 | 1,811 → 1,648 s | 4 → 2 |
| Principal conjunta | 40 | 29 → 30 | 12 → 12 | 0,914 → 0,855 s | 6 → 4 |
| Estrés con luz descendente | 100 | 20 → 17 | 10 → 9 | 0,572 → 0,456 s | 2 → 2 |

La principal no ganó aciertos. En sus 25 cifras lentas comunes, el error subió de 0,672 a 0,708 s. Frente a 334R hubo una falsa alarma adicional y una subestimación nueva. Frente a 364 hubo una subestimación nueva. Respecto de 370R, 376 y 382 no hubo alarmas ni errores nuevos de categoría en ninguna serie. Estos incumplimientos se contabilizan por archivo. El candidato quedó fijado antes de puntuar y no se volvió a ajustar ni se sustituyó por una variante a posteriori.

## Tres hallazgos que cambian el siguiente experimento

**La réplica falla sobre todo al estimar el final.** Sus 11 cifras lentas provienen de cinco manos. Diez se adelantaron al menos medio segundo. El desfase medio absoluto del inicio fue de 0,003 s frente a 1,648 s de error medio de T90. Las manos 30402014 y 30402020 reúnen ocho errores, con varias luces por mano. En esas 11 lecturas la mediana condicional del reloj especializado aún se adelantó 0,881 s en promedio. La réplica combina una cinética doble, cambios espaciales de luz, movimiento y una distribución distinta de compresión. El diseño no identifica cuánto causó cada factor.

**Las seis falsas alarmas fueron detenciones bajo luz descendente.** Todas proceden de lecturas heredadas y se distribuyen por igual entre las tres familias. Se detuvieron al 88 %, 89 %, 89,5 % o 89,9 %. La luz descendente se provocó deliberadamente en todos los casos de estrés, por lo que esta concentración no estima la frecuencia en la práctica. En el tramo desde 6 s, frente a 376, se añadieron cinco cifras y solo una acertó. Se retiraron siete cifras, una de ellas correcta. De las 42 comunes, una dejó de acertar y ninguna se convirtió en acierto. [Análisis de fallos](Fallos388.json).

**La red ordena pares mejor de lo que decide en una toma aislada.** Con luz descendente, el conjunto asignó mayor probabilidad al video con cruce en 92 de 100 pares, frente a 91 de 382. Solo diez pares terminaron con una respuesta útil y rechazo del control frente a once con 376. En la serie principal, 19 de las 64 trayectorias lentas obtuvieron una respuesta en alguna luz y dos la obtuvieron en las cuatro. El error medio del déficit al segundo 9 pasó de 2,032 puntos porcentuales con 382 a 2,047 con 388. [Comparaciones pareadas](Pares388.json).

## Las cinco implementaciones

1. **384. Aprendizaje por pares.** Se usaron 5.404 perfiles de entrenamiento, con 1.545 pares de la misma mano y cinética de partida. La red aprende el orden de cruce y detención, y en la prueba recibe una sola película. Se reservaron 418 perfiles para elegir época y 408 para calibrar en manos separadas. [Matrices y entrenamiento](nube/README.md).
2. **385. Corrección de color.** En 40 manos históricas de desarrollo y con centro simulado conocido, un corrector de 13 variables con cuatro particiones por mano redujo un 26,2 % el error global de contraste a CRF 28 y un 31,8 % el error de la diferencia tardía entre desenlaces. El beneficio individual tardío sigue siendo incierto. Tres pares eran indistinguibles píxel a píxel al decodificar y la corrección conservó los empates. No se utilizó esa referencia privilegiada en la prueba de 388. [Estudio de compresión](Restauracion385.md).
3. **386. Captura directa.** Se ensayó en macOS el código de captura de la app con 16 estímulos sintéticos inmóviles, a dos ajustes por estímulo. El perfil de 13 regiones a 10 Hz requiere 12.000 bytes útiles en 40 s. Con fases conocidas y sin deriva, el lector elemental directo acertó 8/8 recuperaciones y no indicó cruce en 8 controles. Con una deriva añadida de +0,10 niveles R−G hubo 8/8 falsas alarmas. Una cota de ±0,10 con testigo inmóvil permitió 5/8 aciertos y 0/8 falsas alarmas. Al simular una referencia que se mueve en sentido opuesto, fuera de la cota, aparecieron 4/8 falsas alarmas. No hubo pares reales de sensor y MOV disponibles. En la grabación real previa el lector 388 encontró movimiento candidato en el segundo 1,70, con seguimiento incierto y sin T90. [Piloto y límites](Camara386.md).
4. **387. Relojes especializados.** Se contrastaron cuatro familias con cuatro inicializaciones comunes. En la principal todas dieron 30 cifras lentas. El reloj común logró 11 aciertos y las demás alternativas 12. La combinación final se eligió en desarrollo, donde logró 233 aciertos lentos frente a 196 de 376. Esa ventaja no se reprodujo. [Selección previa](Decision387.md).
5. **388. Información disponible.** El laboratorio muestra la probabilidad del cruce, la distribución de tiempo y la probabilidad de acierto de la mejor respuesta candidata antes de decidir. De 59 perfiles con estimación del 60 al 80 %, 46 habrían acertado y 11 eran controles. Solo dos perfiles superaron o igualaron el 80 %. El resultado no permite adoptar un umbral automático. [Calibración y cobertura](Informacion388.json) · [Variantes](Probabilidad388.json).

## Siguiente decisión experimental

Priorizaría conservar el perfil de color antes del códec con un testigo de luz independiente y medir la deriva de ambos por separado. Para ponerlo a prueba se necesita la misma captura con referencia y MOV, sincronizados desde el teléfono. En simulación conviene cruzar las dos formas de recuperación con las mismas manos, compresiones, intensidades de luz y desplazamientos, en vez de cambiar todos esos factores al pasar de una serie a otra. La prueba debe separar las ganancias por rechazar errores de las que proceden de recuperar aciertos en las mismas manos.

## Ejecución y trazabilidad

Tres agentes trabajaron en la generación del banco, la restauración y la captura. Cuatro NVIDIA L4 de Google Cloud Run en dos regiones entrenaron 16 redes con 38.400 pasos y 6.144.000 presentaciones incluyendo repeticiones. Los cuatro trabajadores coincidieron unos 129 s. El cómputo se estimó en 0,221 USD por ejecución o 0,232 USD incluida la espera. La factura y los créditos aplicados no se comprobaron. Solo se transfirieron a la nube los tensores simulados y el código de entrenamiento. Se eliminaron los dos trabajos, la cuenta temporal y el bucket. Se comprobó que tanto los 37 servicios como las cuatro vinculaciones de cuentas de servicio coincidieran con el inventario inicial. [Registro de ejecución](nube/Nube.json).

Se completaron 40 pruebas automatizadas en Python. Las [66 relecturas directas desde los MP4](Paridad388.json) coincidieron con la decisión por lotes, con diferencias numéricas inferiores a 0,0001 s. Se verificó el laboratorio sin conexión a 390 y 1.200 píxeles de ancho.
