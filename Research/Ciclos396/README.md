# Capilar 396–400 · ¿Qué se puede medir cerca de los 8 segundos?

[Abrir el laboratorio](Capilar400.html) · [Comparar cuadros de cinco parejas](Cuadros400.html) · [Protocolo](Plan.md) · [Decisión sellada](Decision400.md) · [Reproducir](Reproducir.md)

**Capilar 400 mejora modestamente frente a 394. Se mantiene 376 como base experimental.** En 192 recuperaciones de 6 a menos de 8 s, 400 añade dos aciertos respecto de 394 y elimina tres falsas alarmas en los controles sin introducir otras frente a ese lector. Frente a 376, evita seis falsas alarmas pero introduce una. En los videos medidos por ambos también empeora el error medio frente a 376. Incumple por tanto dos de los ocho criterios del protocolo. La aplicación y la reserva 2.1.5 permanecieron intactas.

El banco incluye **960 intentos en 48 manos simuladas nuevas**. Hay dos series de 24 manos, cada una con 20 variantes relacionadas. Se mantuvieron 954 MP4 distintos por huella y los seis duplicados. Son pruebas técnicas del mismo simulador. No demuestran precisión clínica, superioridad sobre humanos ni transferencia a cámaras reales.

## Resultado en los mismos videos

| Medida | 376 | 394 | 400 |
|---|---:|---:|---:|
| Cifras en 192 recuperaciones de 6 a <8 s | 43 | 46 | 48 |
| Cobertura puntual de ese tramo | 22,4 % | 24,0 % | 25,0 % |
| Aciertos con error <0,5 s y tramo correcto | 34 | 36 | 38 |
| Aciertos entre las cifras entregadas en ese tramo | 79,1 % | 78,3 % | 79,2 % |
| Aciertos entre los 192 intentos | 17,7 % | 18,8 % | 19,8 % |
| Error absoluto medio de esas cifras | 0,413 s | 0,383 s | 0,374 s |
| Cruces desde 8 s correctamente clasificados, de 192 | 1 | 1 | 2 |
| Cruces desde 8 s llamados cortos | 27 | 13 | 8 |
| Falsas alarmas en 576 controles | 15 | 13 | 10 |
| Confirmación antes del cruce real, de 384 | 0 | 0 | 0 |
| Respuestas útiles entre las 384 recuperaciones | 35 | 37 | 40 |

Una respuesta útil es un acierto puntual antes de 8 s o una categoría prolongada correcta desde ese límite. El tiempo corre desde la primera retirada del operador hasta el 90 % del color recuperado. La confirmación usa hasta 9,90 s posteriores a la retirada. Estimar un tiempo demasiado breve es posible aunque se confirme después del cruce. El programa no predice riesgo clínico.

**Denominadores.** Entre 6 y menos de 8 s, 400 acertó 38 veces, falló la tolerancia en diez cifras y se abstuvo en 144. De esas 144 abstenciones, 73 correspondieron a detención plausible, 44 a tejido sin respaldo y 27 a incertidumbre de lado. Los 960 videos tenían perfil. Considerando las 384 recuperaciones, hubo 56 cifras, incluidas ocho en el lado equivocado, y dos categorías prolongadas. La cobertura puntual global fue 14,6 %, el error medio global 0,582 s y la fracción de respuestas útiles 10,4 %. Hubo 326 abstenciones en recuperaciones. Una abstención no determina si el fenómeno está prolongado.

| Serie | Cifras 394 → 400 | Aciertos | Error medio | Falsas alarmas |
|---|---:|---:|---:|---:|
| Primera, 96 recuperaciones objetivo y 288 controles | 30 → 31 | 22 → 24 | 0,378 → 0,364 s | 8 → 6 |
| Réplica, 96 recuperaciones objetivo y 288 controles | 16 → 17 | 14 → 14 | 0,393 → 0,393 s | 5 → 4 |

### ¿Mejoró el reloj o cambió la selección?

En las **46 cifras compartidas con 394** el error medio pasó de 0,383 a 0,380 s. Se ganaron dos aciertos y se perdieron dos. Las dos cifras adicionales explican toda la ganancia neta. En las **41 compartidas con 376**, el error pasó de 0,340 a 0,394 s. De ahí que la menor media en el conjunto seleccionado sea insuficiente para afirmar que el reloj es mejor. El número de aciertos aumentó en cuatro de las 24 manos objetivo frente a 394, se mantuvo en 18 y bajó en dos.

El remuestreo por mano de 10.000 réplicas da intervalos percentiles del 95 % de −3 a +11 aciertos frente a 376 y de −3 a +7 frente a 394. El cambio de error medio frente a 394 va de −0,032 a +0,013 s. El balance conjunto es prometedor pero la ganancia de precisión no está establecida. La comparación con 394 por remuestreo se añadió como análisis descriptivo tras el examen. [Balance por manos y archivos](Balance400.json).

## Dónde falla

| T90 real del simulador | Intentos | Respuestas de 400 | Útiles |
|---|---:|---:|---:|
| 6 a <7 s | 96 | 37 | 31 |
| 7 a <7,5 s | 48 | 5 | 4 |
| 7,5 a <8 s | 48 | 6 | 3 |
| 8 a <8,5 s | 80 | 6 | 0 |
| 8,5 a 9,4 s | 112 | 4 | 2 |

Solo hubo siete aciertos entre 7 y menos de 8 s. De 8 a menos de 8,5 s las seis respuestas fueron subestimaciones. La mejora frente a 376 se concentra en 6 a menos de 7 s, donde pasa de 26 a 31 aciertos. El contraste débil también concentra fallos. A igualdad de tamaño de grupo se obtienen 9 de 96 aciertos con contraste bajo y 29 de 96 con contraste alto. Con compresión CRF 28 son 12 de 96, con CRF 18 son 26 de 96. Con guante son 20 de 96 y sin guante 18 de 96. El diseño parcial y los pocos sujetos por estrato impiden atribuir esas diferencias a una causa única.

Las diez alarmas proceden de 384 detenciones, ocho de ellas de dos velocidades. Los 192 controles sin evento no generaron ninguna. Frente a 382, 388 y 394 no se introdujeron nuevos errores de lado ni alarmas. Frente a 334R aparecen tres falsas alarmas nuevas y dos subestimaciones nuevas, y frente a 364 aparecen dos de cada tipo. Frente a 370R y 376 se añade una alarma en el mismo archivo. La lista completa está en [Alertas400.csv](Alertas400.csv).

La mano 30601009 con movimiento ilustra ese error. El control se detiene al 89,9 % y la recuperación emparejada cruza a los 7,87 s. La probabilidad neuronal de cruce antes de 8 s fue 82,3 % en el control y 82,8 % en el cruce. La primera diferencia YUV apareció en el cuadro 236 tras la retirada, al llegar al T90. 400 dio 6,86 y 6,94 s respectivamente. El desacuerdo con 376 proviene de aceptar la lectura de 394 con evidencia insuficiente para distinguir esas imágenes. En otra mano, 30602011, ambas películas recibieron la categoría prolongada pese a que solo una llegó. Las primeras diferencias tardaron 9,60 s en aparecer.

En siete parejas no hubo ninguna diferencia de píxeles en toda la película. El lector se abstuvo en las catorce. A los 8 s aún eran indistinguibles 139 de 192 parejas prolongadas y diez de las 192 más cortas. La comparación usa los cuadros decodificados del archivo completo. El códec puede usar información futura. Que dos cuadros difieran tampoco demuestra que esa diferencia sea informativa. [Diseño](Diseno400b.md) · [Pares](Pares400.json) · [Cuadros](Cuadros400.html).

## Las cinco propuestas

1. **396, clasificador de cuatro estados.** Distingue ausencia, detención, cruce antes de 8 s y cruce desde 8 s. Sustituirlo en la política por una probabilidad derivada del reloj no cambió ninguna salida. Al reunir ausencia y detención para comparar los tres estados comunes, el error de Brier fue 0,416 frente a 0,411 del reloj. Un valor menor es mejor. No se demostró ventaja.
2. **397, apoyo de 13 zonas.** Quitar la revisión de calidad en la decisión redujo las cifras de 48 a 46 y los aciertos de 38 a 36. Las alarmas siguieron en diez. La revisión aportó los dos rescates puntuales netos. [Estudio óptico](Calidad397.md).
3. **398, relojes para una o dos velocidades.** Quitar la corrección adicional del experto mantuvo 38 aciertos y dejó el error en 0,373 s frente a 0,374 s. El entrenamiento especializado sigue presente en esa comparación. El brazo de cuatro redes que combina especialización y rasgos locales acertó seis prolongados pero añadió una falsa alarma y una confusión de lado respecto del conjunto. Se conserva como hipótesis.
4. **399, iluminación y movimiento.** El brazo local ordenó correctamente la probabilidad de evento en 341 de 384 parejas frente a 335 del brazo normal. El conjunto alcanzó 339. Ordenar bien dos películas juntas no garantiza poder decidir ante una sola. [Estudio de referencias](Local399.md).
5. **400, integración y verificación.** En 37 de 384 parejas se acertó la recuperación y se rechazó su control. Con 394 fueron 34 y con 376 fueron 30. El resultado de cada película se calculó sin entregar la pareja, la mano ni la cinética al lector. [Auditoría](Auditoria400.json) · [Resultados](Resultados400.json) · [Lecturas](Evaluacion400.csv).

## Verificación y límites

Se entrenaron 16 redes en cuatro NVIDIA L4 simultáneas de Google Cloud. Fueron 51.200 pasos con lotes de 160, equivalentes a 8.192.000 presentaciones de ejemplos repetidos. Los pesos se ajustaron con 6.230 perfiles simulados de 858 manos. La verificación y la calibración usaron otras 82 manos cada una. La estimación de cómputo con espera es de USD 0,43 y la acumulada de la serie es de USD 33,91. Estos valores no son una factura. Se eliminaron dos trabajos temporales, un bucket y una cuenta de servicio. El inventario de servicios y roles comprobado quedó sin diferencias. [Registro](nube/Nube.json) · [Entrenamiento](nube/README.md).

Las 42 pruebas de Python pasaron. Las 77 [relecturas directas](Paridad400.json) desde los MP4 coincidieron con el análisis por lotes, con diferencia máxima por debajo de 0,000001 s. Ambos visores se probaron sin red a 390 y 1.200 píxeles de ancho. La grabación personal corta se comprobó localmente. El movimiento candidato no bastó para confirmar seguimiento ni completar la ventana. No se emitió un T90. No se subieron ni se empaquetaron grabaciones personales.

Corrección documental al texto sellado de desarrollo. En el ejemplo de 7,6 s, la estimación interna del reloj nuevo rondaba 3,8 s y la salida de 394 era 3,66 s. La decisión sellada se conserva literalmente para proteger la trazabilidad. La comprobación de estilo detectó una diferencia en el orden de importaciones de datos396.py. Se conservó el archivo exacto que produjo las matrices.

## Siguiente prueba recomendada

Priorizaría distinguir la detención en curvas de dos velocidades mediante cambios locales posteriores al supuesto cruce, comparando exactamente el mismo tejido con una referencia externa. El ensayo debería incluir pares con el mismo inicio y finales divergentes, un brazo sin el experto adicional y otro con verificación temporal explícita. Mediría por separado el grupo de 7 a 8,5 s, la pérdida al comprimir el mismo video y el error entre mediciones comunes. En paralelo hace falta una captura real sincronizada del iPhone y su MOV con iluminación registrada y una referencia de tiempo independiente. Esta evaluación queda cerrada para elegir umbrales.
