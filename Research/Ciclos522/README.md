# Capilar 522–526 · Fiabilidad local del color

**526 pasa el criterio técnico prefijado frente a 496 y queda como base experimental para replicación.** Añade dos avisos correctos ≥8 s, en dos manos distintas, sin nuevos errores en este banco. Se mantienen los dos falsos positivos, las seis falsas prolongaciones y las nueve cifras cortas de 496. La aplicación de iPhone permanece sin cambios. No hay validación clínica.

[Explorar 648 películas simuladas a través de sus señales](Capilar526.html) · [Método](Arquitectura525.md) · [Revisión con Gemini Neon](Decision526.md) · [Reproducción](Reproducir.md)

## Examen independiente del ajuste

72 manos generan 216 recuperaciones y 432 controles en tres codificaciones. Hay 647 contenidos distintos entre los 648 archivos. Las decisiones se contrastaron por hash, sin eliminar duplicados. Los resultados de las tres codificaciones pertenecen a la misma mano. [Plan](Plan526.md) · [Comparación por película](Comparacion526.csv) · [Resultados completos](Resultados526.json).

| Medida | 496 | 520 | 520R | 526 |
|---|---:|---:|---:|---:|
| Respuestas en recuperaciones | 84/216 | 89/216 | 86/216 | 86/216 |
| Aciertos útiles | 55/216 | 59/216 | 56/216 | 57/216 |
| Aciertos por respuesta en recuperaciones | 65,5 % | 66,3 % | 65,1 % | 66,3 % |
| Aciertos de 8 a 8,5 s | 16/81 | 20/81 | 17/81 | 18/81 |
| Falsos positivos en controles | 2/432 | 2/432 | 2/432 | 2/432 |
| Falsas prolongaciones | 6/108 | 6/108 | 6/108 | 6/108 |
| Cifras cortas en recuperaciones ≥8 s | 9/108 | 9/108 | 9/108 | 9/108 |
| Error absoluto medio en cifras del lado correcto | 0,429 s | 0,443 s | 0,443 s | 0,429 s |

El acierto útil exige confirmar después del primer cruce programado del 90 %. Antes de 8 s se pide una cifra del lado correcto con error absoluto inferior a 0,5 s. Desde 8 s se exige exclusivamente un aviso ≥8 s. Los 28 aciertos numéricos de 42 cifras del lado correcto se mantuvieron. La ganancia es de clasificación. El 520 original obtuvo más aciertos en este examen y había producido errores adicionales en su examen previo. El 526 fue el único candidato prefijado aquí.

Los dos avisos nuevos correspondieron a 8,10 s con guante y dedo vecino en RGB, y a 8,43 s sin guante en CRF18. La ganancia de cobertura fue de 0,93 puntos porcentuales. El intervalo percentil del 95 % en 10.000 remuestreos por mano va de 0 a 2,31 puntos. La ganancia es incierta. En la comprobación retrospectiva sobre 216 archivos de [520R](Historial526.json) no cambió ninguna respuesta frente a 496. Se requiere otra cohorte prospectiva.

## ¿Aprendió el modelo dónde mirar?

En una intervención de iluminación local, el peso medio por celda afectada cayó de 4,00 % a 1,41 %. La asignación aprendida redujo el desplazamiento medio del reloj de 0,033 s con pesos uniformes a 0,013 s. Permutar los pesos llevó el cambio a 0,037 s. Frente a parpadeo cromático el peso subió de 4,00 % a 4,13 % y frente al intercambio de parches quedó cerca de 4,04 %. La respuesta es específica de la degradación. El enmascaramiento de celdas ausentes funciona por construcción.

En 162 recuperaciones de 7 a 8,5 s, el error medio del reloj interno pasó de 0,367 s en la red 517 a 0,359 s en 525. Intervalo por mano del cambio de −0,025 a +0,009 s. En las variantes con atención la retirada de información espacial elevó el error a 0,792 s y la retirada de información global a 0,411 s. Son intervenciones internas sobre los mismos modelos. La reconstrucción redujo el error de contraste logarítmico en torno a 7,4 % en CRF18 y 9,6 % en CRF28. El contexto bilateral añadió poca diferencia en tiempo.

[Intervenciones](Intervenciones522.json) · [Controles de posición y dependencia](Controles523.json) · [Reconstrucción y tiempos](Contraste524.json) · [Rechazos y cobertura por codificación](Limites526.json)

## Qué sigue

En CRF28 solo hubo 11 respuestas y seis aciertos útiles entre 72 recuperaciones. El siguiente reto es distinguir el parpadeo de la persistencia de color, seguir la misma textura al deformarse el tejido y separar una pérdida de señal global de un área local defectuosa. Se debe probar con manos y cámaras reales, referencias de tiempo independientes y recortes de duración variable. La reducción de falsas alarmas heredadas sigue abierta.
