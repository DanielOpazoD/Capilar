# Decisiones que se someten al examen 642

El criterio se fijó en [Criterio642.md](Criterio642.md). La selección de umbrales usó desarrollo, incluidos sus errores. [Desarrollo641.json](Desarrollo641.json) muestra lo que motivó los ensayos. No se asigna una interpretación probabilística a las puntuaciones. No se usa el identificador de la escena, la modalidad de cámara ni la etiqueta programada para decidir.

- 636 es el lector previo.
- 639T mueve una cifra previa un 55 % hacia el reloj de 639, con un desplazamiento máximo de 275 ms. La corrección exige una predicción válida dentro de la ventana. En desarrollo, el reemplazo íntegro empeoró la cámara de base y mejoró más las condiciones alteradas.
- 640V retira una cifra en caso de evidencia conjunta de recuperación parcial enmascarada, de un cruce tardío o de muy poco apoyo en dos estimaciones. El reloj extendido aislado también penaliza algunos cruces de 7,5 a 8 s. Se exige corroboración.
- 641S, 641M y 641A añaden tres conjuntos anidados de mediciones nuevas. Las tres variantes piden concordancia entre redes, poco déficit residual, baja posibilidad de cruce tardío y respaldo tanto de la comparación por pares como de los clasificadores de llegada y mezcla. Ninguna puede reabrir un veto de 640V.
- 641G suma a 641A la posibilidad de reconsiderar una señal con una desviación final pequeña en la curva tisular y en la fase estimada, ambas sujetas a los tres modelos extendidos. Se exige además baja evidencia de mezcla a lo largo de la cola. Es la alternativa de mayor cobertura en desarrollo.

En las 9.216 llegadas de desarrollo, sumando exposiciones correlacionadas, 641G agrega 201 mediciones y pierde 11. Las alarmas pasan de 356 a 336 y las anticipaciones de 45 a 38. La evaluación posterior usará e642 y f642 y el veto adicional Swift sin volver a ajustar estos lectores.
