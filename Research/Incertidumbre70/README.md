# Capilar 70 · Incertidumbre del color residual

17 de diciembre de 2026 · Investigación en video simulado

**70C añadió una lectura acertada entre 640 rellenos lentos nuevos.** La cobertura pasó del 3,44 % al 3,59 %. No aparecieron falsos positivos nuevos en los 1.280 controles principales. El lector anterior ya daba tres. La ganancia de 0,16 puntos porcentuales es pequeña y su intervalo por remuestreo incluye cero. El candidato queda en investigación. No se actualizó el lector Swift ni la aplicación de iPhone.

## Resultado que decide

La referencia es la cadena experimental de 67 complementada por 69B. Ambas se aplicaron primero a los mismos archivos. 70C solo puede aportar una cifra tras una abstención. T90 sigue siendo el tiempo desde el primer movimiento de retirada hasta recuperar el 90 % de la señal simulada del tejido comprimido.

| Dos exámenes, 320 manos y 1.920 videos | Referencia | Con 70C |
|---|---:|---:|
| Cifras válidas en 640 cruces de 6 a 9,5 s | 22 | 23 |
| Cobertura | 3,44 % | 3,59 % |
| Error absoluto inferior a 0,5 s | 12 de 22 | 13 de 23 |
| Aciertos sobre todos los cruces | 1,88 % | 2,03 % |
| Error absoluto medio de las cifras válidas | 0,588 s | 0,577 s |
| Percentil 90 del error absoluto | 1,400 s | 1,393 s |
| Falsos positivos en 1.280 controles | 3 | 3 |
| Emisiones anteriores al cruce verdadero | 0 | 0 |
| Cifras válidas en 320 cruces de 6 a menos de 7,5 s | 16 | 17 |
| Cifras válidas en 320 cruces de 7,5 a 9,5 s | 6 | 6 |
| De ellas, cifras en 84 cruces de 9 a 9,5 s | 0 | 0 |

La nueva medición apareció en la réplica con óptica alternativa. El operador llevaba guante, había dos dedos visibles y el modelo de recuperación incluía una pausa. El tiempo simulado fue 6,425 s, el calculado 6,101 s y el error 0,324 s. La localización inicial estimada quedó a 1,02 píxeles del centro de referencia en la rejilla de 48 × 80. En la cámara principal se mantuvieron 9 cifras. En la réplica se pasó de 13 a 14. La diferencia de cobertura de los dos grupos juntos tuvo un intervalo percentil del 95 % de 0,00 a 0,47 puntos porcentuales con 5.000 remuestreos pareados por mano.

Hubo cuatro propuestas de 70C, todas con error inferior a medio segundo. Tres ya tenían una cifra y se conservó la anterior. Entre las 618 recuperaciones sin cifra válida anterior, 575 no pasaron la primera comprobación conjunta de señal y relojes, 25 no superaron el margen frente a una detención y 8 no tenían seguimiento. Quedaron 10 casos, de los que solo uno pasó los controles restantes. La red sin vetos, usando únicamente puntuación media positiva, habría dado 224 cifras válidas y 133 falsos positivos. La limitación dominante es separar las explicaciones posibles del cambio de color.

## Cuánta incertidumbre reconoce

| Magnitud del examen principal | Resultado |
|---|---:|
| Videos con observaciones utilizables | 1.897 de 1.920 |
| Error absoluto medio del verde difuso residual | 0,462 niveles de 255 |
| Error si siempre se supusiera residuo cero | 1,246 niveles |
| Ancho medio de la banda adaptativa frente a la fija | 2,36 frente a 3,03 niveles |
| Manos cubiertas por la banda adaptativa frente a la fija | 89,0 % frente a 89,3 % |
| Videos cubiertos por la banda adaptativa | 97,6 % |
| Manos cubiertas en controles difíciles | 83,3 % |
| Manos cubiertas al cambiar el tope de recuperación | 32,9 % |

La banda general de verde se calibró para el 90 % de las manos. Se exige cubrir todos los videos legibles de cada mano. Hubo 318 manos evaluables de 320. La cobertura fue del 86,0 % con guante y del 91,9 % sin guante. El intervalo adaptativo se estrechó un 22 % en promedio respecto del de ancho fijo, con una cobertura por mano algo inferior. La banda del tiempo de la red en cruces reales midió de media 3,97 s de ancho. No justifica informar tiempos aislados con precisión de décimas.

**El fallo más informativo está en los topes de recuperación.** En 80 manos se alteró solo el máximo al que llegaba el tejido. Al parar al 80 %, el déficit real fue del 20 % y la estimación media quedó en el 10,7 %. En los topes del 89,5 % y 89,9 % ambos promedios estimados fueron próximos al 9,9 %. La red concentra respuestas alrededor del nivel que más vio en los ejemplos detenidos. Las barreras de decisión evitaron añadir cifras falsas en ese barrido. La estimación del residuo no se puede asumir fiable ante una trayectoria diferente.

La diferencia mediana de verde ideal entre una recuperación y su gemela detenida disminuyó de 1,063 niveles para 6 a 7,5 s a 0,587 para 7,5 a 9 s y 0,168 para 9 a 9,5 s, en parejas legibles. La puntuación del clasificador ordenó correctamente el 84,5 %, el 76,8 % y el 68,7 % de esas parejas, respectivamente. La comparación pareada se hizo tras predecir cada película por separado. Ese diagnóstico no equivale a reconocer un cruce aislado.

## Seguridad y regresión

| Banco | Videos | Controles | Válidas antes → después | Aciertos antes → después | Falsos positivos antes → después |
|---|---:|---:|---:|---:|---:|
| Dos exámenes lentos | 1.920 | 1.280 | 22 → 23 | 12 → 13 | 3 → 3 |
| Detenciones difíciles, nulos y activos | 576 | 576 | 0 → 0 | 0 → 0 | 1 → 1 |
| Topes del 80 al 95 % | 480 | 320 | 5 → 5 | 2 → 2 | 0 → 0 |
| Regresión de 68 y 69 | 7.680 | 5.120 | 316 → 325 | 201 → 208 | 29 → 29 |

El archivo de decisiones contiene 10.656 identificadores distintos de 1.776 manos. Se conservaron las 376 cifras previas, incluidos los 33 errores de emisión. De las diez cifras nuevas, ocho quedaron a menos de 0,5 s. Ocho fueron de seis segundos o más y siete de esas ocho cumplieron el objetivo de error. El resultado principal sigue siendo el de las 320 manos nuevas. Los bancos históricos se usan como regresión. Cero falsas emisiones nuevas en 320 manos admite un riesgo de al menos una por mano de hasta el 0,93 % como límite superior unilateral del 95 %, suponiendo manos independientes del mismo generador. No implica riesgo cero en personas.

## Implementación y verificaciones

- Tres redes de 798.239 parámetros cada una aprendieron a estimar la incertidumbre del verde residual, el déficit restante y el tiempo condicionado a un cruce. En Google Cloud se ejecutaron 4.800 pasos por red en tres NVIDIA RTX PRO 6000. Los mínimos de pérdida de verificación aparecieron en los pasos 420, 360 y 300. Se eligieron esos pesos. Se procesaron 4.416 secuencias de entrenamiento, 4.371 utilizables, y 672 de selección. Solo se transfirieron observaciones sintéticas y los dos programas necesarios. Se verificaron las firmas y el cierre de los recursos temporales.
- El cálculo orientativo de cómputo es USD 0,87, aplicando las tarifas de [Cloud Run](https://cloud.google.com/run/pricing) a toda la espera del cliente en las tres tareas y de [Cloud Build](https://cloud.google.com/build/pricing) a la compilación. Es una estimación conservadora de esos componentes. La factura, los créditos y los cargos accesorios no se verificaron.
- Gemini Neon propuso separar la estimación temporal de la prueba de cruce, linealizar el contraste local y descontar la pendiente al evaluar el ruido. Fable 5.2 propuso el análisis de sensibilidad frente a distintas detenciones, la comparación con el contraste ideal y una comprobación de la cota por mano. La selección final se comprobó en los bancos cerrados. [Protocolo](Plan.md) · [Contrastes](Contrastes.md) · [Desarrollo de 70B](RevisionB.md) · [Cierre de 70C](RevisionC.md).
- En 28 videos se verificó que recortar en el instante de decisión o sustituir los cuadros posteriores mantenía el resultado. Recortar medio segundo antes impidió emitir. En las cuatro propuestas la máxima diferencia entre la lectura individual y el lote fue inferior a 0,00002 s. No se usaron videos personales ni la reserva 2.1.5.
- [Método y reproducción](Metodo.md) · [Resultados completos](Resultados.json) · [Incertidumbre](Incertidumbre.json) · [Separación de los gemelos](Margen.json) · [Auditoría](Auditoria.json) · [Pruebas](Pruebas.json) · [Nube](Nube.json).

La prioridad siguiente es enseñar una distribución continua de detenciones, incluir derivas del color de reposo y separar en la evaluación las leyes de recuperación nunca vistas. Hace falta contrastar el método con grabaciones reales independientes y una referencia externa antes de considerar cualquier uso clínico.
