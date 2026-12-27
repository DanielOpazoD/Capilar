# Capilar 504–508 · ¿Ayuda recordar más tiempo el color del pulpejo?

**Se conserva 496 como referencia de investigación.** Las 432 decisiones coincidieron, incluidas las abstenciones, horas de decisión y cifras. La ganancia de 18 aciertos en desarrollo no se reprodujo en ninguna de las tres series nuevas. No hay mejora demostrada de cobertura o precisión. Tampoco aparecieron nuevos falsos positivos ni falsas prolongaciones.

[Abrir el informe interactivo](Capilar508.html) · [Comparar los 432 archivos](Comparacion508.csv) · [Revisar errores](Revision508.csv) · [Reproducir](Reproducir.md)

## Qué se midió

El T90 es el primer cuadro en el que la recuperación programada de 13 regiones del pulpejo alcanza el 90 %, contado desde el inicio de la retirada. Antes de ocho segundos se exige una cifra con error absoluto menor de 0,5 s. A partir de ocho segundos se requiere evidencia de cruce y se informa únicamente ≥8 s. Los controles se detienen en 89 o 89,5 % o carecen de blanqueamiento. Una respuesta en controles o emitida antes del T90 es un falso positivo. Una alerta ≥8 s para un T90 más rápido es una falsa prolongación. El error inverso se contabiliza por separado.

Se usaron 48 manos sintéticas de evaluación. Cada mano aporta una recuperación y dos controles, cada uno en RGB sin pérdida, CRF 18 y CRF 28. La unidad de remuestreo es la mano. Las [reglas de adopción](Plan508.md) y el [sello del lector](Sello508.json) se establecieron antes de puntuar los casos nuevos. Las ocho manos de desarrollo quedaron fuera del examen. La reserva 2.1.5 no intervino.

| Examen sintético | 496 | 508 |
|---|---:|---:|
| Cobertura de recuperaciones | 56/144 (38,9 %) | 56/144 (38,9 %) |
| Aciertos útiles sobre recuperaciones | 35/144 (24,3 %) | 35/144 (24,3 %) |
| Aciertos entre respuestas a recuperaciones | 62,5 % | 62,5 % |
| Cifras con error menor de 0,5 s | 26/35 | 26/35 |
| Error absoluto medio en cifras del lado correcto | 0,379 s | 0,379 s |
| Avisos correctos entre todas las alertas ≥8 s | 9/9 | 9/9 |
| Falsos positivos en controles | 3/288 | 3/288 |
| Decisiones anteriores al T90 | 0/144 | 0/144 |
| Falsas prolongaciones con T90 <8 s | 0/72 | 0/72 |
| Cifras cortas con T90 ≥8 s | 12/72 | 12/72 |
| Manos con al menos dos codificaciones acertadas | 10/48 | 10/48 |

| T90 programado | Archivos | Respuestas 496 → 508 | Aciertos 496 → 508 |
|---|---:|---:|---:|
| Menos de 7 s | 18 | 11 → 11 | 7 → 7 |
| 7 a menos de 8 s | 54 | 24 → 24 | 19 → 19 |
| 8 a 8,5 s | 54 | 15 → 15 | 5 → 5 |
| Más de 8,5 s | 18 | 6 → 6 | 4 → 4 |

La cobertura incluye respuestas erróneas. El error medio se calcula sobre las 35 cifras de recuperaciones realmente anteriores a ocho segundos. Excluye 12 cifras que clasificaron como rápidas recuperaciones prolongadas. Los tres falsos positivos aparecieron en detenciones de dos manos, dos en CRF 18 y uno en CRF 28. Se acertó al menos una codificación de 23 manos y las tres versiones de solo dos manos. El resultado nulo es exacto sobre este banco, no una garantía de seguridad futura. [Métricas por serie, mano y codificación](Resultados508.json).

## Cinco ciclos

1. **[504 · Memoria óptica](Memoria504.md).** Comparar seis ventanas del mismo tejido y repetir el ajuste retirando una observación cada vez para detectar cambios dominados por un cuadro.
2. **[505 · Memoria neuronal](Red505.md).** Entrenar 16 redes recurrentes en cuatro tareas L4 de Google Cloud con 472 manos sintéticas anteriores, 387 de entrenamiento y 85 de selección. Examinar cuatro prefijos desde 8,25 hasta 9,75 s. Los 4,9 millones de ejemplos procesados incluyen repeticiones.
3. **[506 · Freno](Freno506.md).** Contrastar la dispersión neuronal y la velocidad de recuperación antes de aceptar una prolongación.
4. **[507 · Revisión de abstenciones](Decision508.md).** Mantener toda respuesta de 496 y exigir corroboración para emitir una nueva a 9,9 s desde la retirada estimada. La revisión con Opus 5.6 en esfuerzo máximo motivó la separación entre cruce físico y detección tardía, el control por mano y el análisis de repetibilidad. Se calibró con material de desarrollo. Los índices son evidencia experimental, sin calibración clínica.
5. **[508 · Examen separado](Banco508.md).** Tres series, 432 archivos distintos y etiquetas excluidas de la inferencia. El recálculo de las tres redes desde los datos archivados reprodujo las decisiones. En la [relectura de 36 MP4](Paridad508.json) coincidieron las decisiones y las desviaciones de tiempos y señales fueron inferiores a 0,000001.

## Dónde se perdió la mejora

De 88 recuperaciones sin respuesta de 496, 11 carecían de seguimiento suficiente y 13 más tenían celdas ópticas ausentes. De las 64 restantes, 54 no corroboraron la llegada en la vía principal y ninguna superó la vía auxiliar. En el tramo 8–8,5 s quedaron 39 abstenciones y se heredaron diez cifras demasiado cortas. La regla de conservar cada respuesta impide corregirlas. El error inicial mediano de la retirada en esa franja fue de −0,017 s. [Diagnóstico por etapa](Diagnostico508.json).

| Prueba de retirar un componente | Aciertos adicionales en el examen | Nuevos FP en desarrollo | Nuevas falsas prolongaciones en desarrollo |
|---|---:|---:|---:|
| Sin memoria óptica | 2, de una misma mano | 1 | 0 |
| Sin secuencia neuronal | 1 | 1 | 3 |
| Sin freno | 1 | 0 | 5 |

Todos esos aciertos del examen corresponden a T90 entre 8 y 8,5 s. Ninguna de esas tres variantes añadió errores en el examen, pero sí en [desarrollo](Desarrollo507.json). No se pueden sumar las ganancias como si se hubiera evaluado una regla conjunta. El candidato completo mantuvo todos los vetos. Cambiar el umbral ahora usaría las respuestas del examen para diseñar el lector.

## Recuperación y tiempo son tareas distintas

La discriminación global de recuperación frente a ambos controles mejoró entre el primer y el último prefijo recurrente. En cambio se deterioró la identificación del lado de ocho segundos en recuperaciones de 7 a 8,5 s. El área bajo la curva ROC resume el orden entre clases, independientemente del umbral de decisión.

| Medida exploratoria | 8,25 s | 8,75 s | 9,25 s | 9,75 s | Red 500 previa |
|---|---:|---:|---:|---:|---:|
| AUC de recuperación | 0,933 | 0,934 | 0,946 | 0,953 | 0,953 |
| AUC de lado de ocho segundos | 0,702 | 0,685 | 0,680 | 0,667 | 0,785 |
| Recuperación con mayor puntuación que su gemela detenida | 139/144 | 135/144 | 137/144 | 134/144 | 136/144 |

En los pares de 8–8,5 s la red ordenó bien 53/54 inicialmente y 49/54 al final. La diferencia entre esos prefijos fue −7,4 puntos porcentuales, con intervalo de remuestreo del 95 % de −14,8 a 0. Es un indicio exploratorio. La comparación gemela exige dos películas y no mide sensibilidad de una toma aislada. En CRF 28, 14/48 recuperaciones y detenciones aún tenían píxeles idénticos hasta el cruce. Reconocer más tarde una diferencia visible puede desplazar el reloj.

## Próxima hipótesis

Congelar una estimación del tiempo de cruce a partir del cambio local temprano y permitir que las observaciones posteriores confirmen o refuten la llegada, sin desplazar automáticamente ese tiempo. Enseñar al modelo cuándo dos trayectorias todavía no son distinguibles y entrenar con máscaras de visibilidad para las celdas perdidas. Probar por separado la revisión de cifras demasiado cortas, exigente en el lado de ocho segundos. Evaluar con manos y cámaras nuevas antes de considerar otro cambio de referencia.

Ensayo retrospectivo sobre simulaciones de una misma familia, sin reflejos intensos ni capturas directas nuevas del iPhone. Los controles del mismo simulador no cubren todas las fuentes de error reales. No se instaló una versión nueva de la app. No hay validación clínica.
