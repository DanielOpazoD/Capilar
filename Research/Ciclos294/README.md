# Capilar 294–298 · Señal débil y cambios locales de luz

**Se conserva Capilar 244 como referencia y la aplicación sigue sin cambios.** El candidato 298 redujo las falsas alarmas frente a cambios artificiales de iluminación, pero se abstuvo en todas las recuperaciones sometidas a esas alteraciones. En los dos bancos principales ganó una sola medición frente a 244. El beneficio no se repitió en confirmación.

[Decisiones por video](Tomas299.csv) · [Resultados completos](Resultado299.json) · [Protocolo](Protocolo.md) · [Regla congelada](Decision.md) · [Reproducción](Reproducir.md)

## Resultados de 6 a menos de 8 s

Los bancos de examen y confirmación suman 192 manos simuladas, 768 recuperaciones y 768 controles. Cada mano tiene cuatro escenas con y sin movimiento y cambio de luz. Se fijó la exposición programada para todos los contrastes. El contraste base es la intensidad mínima del simulador. Su relación con la amplitud de una grabación real está pendiente de medir.

| Lector o grupo | Cifras válidas | Cobertura | Error <0,5 s | Aciertos entre cifras | Error absoluto medio | Falsas alarmas |
|---|---:|---:|---:|---:|---:|---:|
| 244 | 204/768 | 26,56 % | 185 | 90,69 % | 0,2303 s | 0/768 |
| 292 | 206/768 | 26,82 % | 187 | 90,78 % | 0,2309 s | 0/768 |
| 298 | 205/768 | 26,69 % | 186 | 90,73 % | 0,2316 s | 0/768 |
| 298 con contraste base | 39/384 | 10,16 % | 36 | 92,31 % | 0,2536 s | 0/384 |
| 298 con contraste aumentado | 166/384 | 43,23 % | 150 | 90,36 % | 0,2264 s | 0/384 |

**298 acertó en 186 de las 768 recuperaciones (24,22 %)**, entregó 19 tiempos con error ≥0,5 s y se abstuvo en 563. El criterio de acierto es estricto. Se cuenta como falso positivo cualquier cifra en un control o una decisión anterior al cruce simulado. La fecha se mide desde la retirada estimada y la decisión se toma retrospectivamente a los 9,9 s. Los errores de fecha después de un cruce auténtico se contabilizan aparte.

En examen pasó de 89/100 aciertos de 244 a 90/101. La única alta dio 7,364 s frente a 7,853 s, con error de 0,488 s, muy cerca del límite. En confirmación ambos lograron 96/104. Las fechas comunes son idénticas. Los intervalos de 298 incluyeron 200 de 205 referencias, con anchura mediana de 1,21 s. Cubrieron todas las fechas en 60 de las 64 manos que recibieron alguna cifra. En 30.000 reponderaciones por mano, ninguna mejoró simultáneamente cobertura, proporción de aciertos y error medio sin elevar los errores grandes. Una sola mano explica el cambio.

## La prueba de iluminación

Se recodificaron y rastrearon de nuevo 480 copias. Las tres primeras condiciones comparten doce manos históricas. Las últimas dos comparten otras doce del examen. Estas copias no incrementan el número de manos independientes. Se conservaron en el denominador 24 copias sin registro útil.

| Condición | Falsas alarmas 244 → 298 entre 48 controles | Recuperaciones medidas 244 → 298 entre 48 | Aciertos 244 → 298 |
|---|---:|---:|---:|
| Recodificación neutra histórica | 0 → 0 | 1 → 1 | 1 → 1 |
| Rampa cromática global | 8 → 0 | 8 → 0 | 0 → 0 |
| Rampa local fija | 3 → 1 | 6 → 0 | 0 → 0 |
| Recodificación neutra nueva | 0 → 0 | 8 → 8 | 7 → 7 |
| Mancha cromática móvil | 11 → 0 | 17 → 0 | 5 → 0 |

En las tres alteraciones cromáticas, 298 evitó 21 de 22 falsas alarmas de 244 y no creó otras. También pasó de 31 a **cero** cifras válidas en 144 recuperaciones. Esto muestra el alcance del veto y deja pendiente la recuperación de señal útil en presencia de esa luz.

El control local restante, mano 22400011, conservó la cifra de 244 de 5,28 s. El halo mostró una excursión de 0,071 y la falange de 0,025, 0,030 y 0,018 en log(R/G). Una zona quedó justo por debajo del corte de 0,025 antes de redondear. La red dio una puntuación de 0,739. Las cifras heredadas solo se someten al veto de deriva. No se cambió el umbral tras conocer el fallo.

## Qué distingue realmente la red

En un experimento diagnóstico, se comparó cada recuperación con la detención de la misma escena. El lector normal solo recibe una toma. La tabla muestra cuántas veces el indicador fue mayor en el miembro recuperado de la pareja. Este orden no prueba que se conozca el T90.

| Indicador | Contraste base, 384 pares | Contraste aumentado, 384 pares |
|---|---:|---:|
| Cambio directo del centro | 351 | 383 |
| Centro corregido por halo | 306 | 369 |
| Centro corregido por falange | 334 | 379 |
| Centro corregido por plano periférico | 239 | 306 |
| Puntuación media de las redes | 364 | 380 |

El plano elimina exactamente una deriva lineal ideal en las pruebas unitarias. En estas escenas, también puede borrar recuperación compartida entre centro y borde. La red ordena bien los pares de contraste base, pero al usar aisladamente un corte de 0,95 solo lo superan 64 recuperaciones y dos controles. Al introducir una rampa de color solo en las cinco zonas centrales de los perfiles, lo superan 56 recuperaciones y cero controles. La intervención en perfiles no reproduce los efectos de recodificación y seguimiento de los MP4. [Auditoría por pares](Huella299.json).

De las 384 recuperaciones de contraste base, 316 se detuvieron en filtros previos al nuevo análisis y ocho por geometría. Hubo 272 rechazos por dispersión y 251 por riesgo de detención entre esas 316, con causas superpuestas. En 273 fallaban al menos dos criterios. Solo 20 de esas 316 superaron 0,95 en la red aislada. De las 20, la fecha mediana de las redes acertó en nueve y erró por al menos 1 s en ocho. Sustituir los filtros por la puntuación de cruce sería prematuro. [Detalle de rechazos](Rechazo299.json).

## Límite temporal e histórico

En el banco adicional de 96 manos, de 7,5 a menos de 8,5 s, 298 dio 56/384 cifras y 42 aciertos frente a 54 y 41 de 244, con cero falsas alarmas en 384 controles. De las 192 recuperaciones de 8 s o más, ambos dieron **9 resultados de ≥8 s, 25 por debajo de 8 s y 158 abstenciones**. La salida visible sigue limitada a ≥8 s. Una abstención no autoriza a informar ≥8 s.

En las 51 series históricas de 35.520 videos, se pasó de 3.777 a 3.822 cifras válidas y de 3.508 a 3.539 aciertos. Los falsos positivos bajaron de cinco a cuatro, sin identidades nuevas. De las 70 altas, 56 acertaron. Se descartaron 25 aciertos, incluidos dos rápidos de la misma mano. Los errores ≥1 s pasaron de 22 a 24. Las dos altas con error grande adelantaron 7,65 a 6,61 s y 7,99 a 6,94 s. En ambas, las redes y el reloj previo estaban de acuerdo. El error medio histórico subió de 0,2017 a 0,2040 s.

## Cinco ciclos

1. **294** entrenó ocho redes temporales, dos réplicas por familia, sobre 5.709 perfiles de 125, 131 y 137. Se compararon entrenamiento de referencia, atenuación de señal, perturbación espacial de iluminación y ambas. Cada red reconoce 38 ventanas posibles de cruce y una opción sin cruce, además de estimar déficit residual y dispersión. Se eligió el paso por pérdida en los 1.915 perfiles de 143.
2. **295** estimó la deriva sostenida de rojo respecto de verde sobre 19 pares de ventanas en el halo y tres zonas de falange. Contrasta ruido y dirección del cambio respecto del azul.
3. **296** ajustó un plano robusto por canal sobre ocho zonas de borde en RGB linealizado logarítmico. Se calcularon persistencia y dirección residual en cinco zonas centrales. La proyección perpendicular al cambio del borde se mantuvo como diagnóstico.
4. **297** comprobó cuánto varía el reloj al introducir luz radial, y ensayó cambios de velocidad por interpolación sobre perfiles de selección. La perturbación combinada redujo el desplazamiento mediano bajo una variación de luz de 0,255 a 0,013 s frente a la familia sin aumentos. A la vez, el error temporal de esa familia aumentó de 0,457 a 0,490 s. En el conjunto de ocho redes, 91 de 174 casos conservaron puntuación alta al acelerar y 33 de 159 elegibles al ralentizar. Las fechas se movieron en el sentido esperado en todos esos casos, con desplazamientos medianos de −1,21 y +1,16 s frente a −1,39 y +1,64 s esperados. El recorte en los extremos y la selección de casos impiden generalizar. [Sensibilidad](Sensibilidad297.json).
5. **298** conservó las fechas de 244 salvo abstención. Las nuevas lecturas exigen respaldo espacial, estabilidad al perturbar la luz, acuerdo temporal y distancia al límite de 8 s. La contribución de la red a esas fechas se limitó al 25 %. Se desarrolló en 149, 155 y 161, se calibraron intervalos en 167 y se congelaron [pesos y regla](Sello298.json) antes de 299. Pasaron seis pruebas unitarias y se comprobó la [paridad de 21 MP4](Paridad299.json) con diferencia máxima inferior a 0,001 s.

## Colaboración y cómputo

Se consultó a Gemini Neon en intensidad xhigh y a Claude con el identificador de Opus 5.6 y esfuerzo máximo usando este [resumen sin videos](Consulta.md). El cliente de Claude emitió una advertencia inicial de modelo desconocido y luego informó uso de `claude-opus-5-6`. No se pudo verificar la versión por otra vía. De Gemini se probaron el plano espacial y la sensibilidad a cambios de velocidad. De la consulta a Claude se incorporaron la exposición fija, la frontera de 8 s y la prueba de imitación sin señal en los testigos. Ninguno recibió videos personales ni la reserva 2.1.5.

La primera compilación superó su tiempo límite. Se canceló la segunda después de iniciar el entrenamiento con una imagen de Google para PyTorch 2.4.0 y CUDA 12.4. En cuatro NVIDIA L4 de Cloud Run se completaron 25.600 pasos. La simultaneidad máxima de cuatro GPU duró 4,68 s. Se validaron los pesos y se eliminaron los dos trabajos, dos depósitos, un registro y dos cuentas temporales. La comprobación final confirmó el conjunto anterior de 37 servicios y cuatro asignaciones de roles a cuentas de servicio. [Registro agregado](nube/Nube.json).

La estimación de cómputo es de USD 0,53 por duración de ejecución o USD 0,70 incluyendo la espera del cliente y ambos intentos de compilación. El acumulado estimado llega a USD 30,93 sobre el límite de USD 100. Se usaron tarifas de [Cloud Run](https://cloud.google.com/run/pricing) y [Cloud Build](https://cloud.google.com/build/pricing) con una provisión conservadora de USD 0,006/min para el primer intento. La factura, otros cargos y el saldo de créditos pueden diferir.

## Próxima prueba

Evaluar dos decisiones separadas en manos nuevas. Primero, reconocer si el tejido recupera color bajo una perturbación local. Después, comprobar si hay evidencia suficiente para fechar el cruce. Comparar con una referencia óptica que no esté dentro del área de compresión, con luz local y recuperación variando independientemente. Exigir que se conserven aciertos bajo iluminación alterada además de evitar falsas alarmas. Probar las grabaciones reales autorizadas en una evaluación independiente.

Los datos de esta ronda son simulaciones técnicas. No acreditan validación clínica ni superioridad frente a una persona.
