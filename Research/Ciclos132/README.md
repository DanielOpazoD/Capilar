# Capilar 132–136 · Qué se puede anticipar en diez segundos

[Laboratorio con 34 videos](Panel.html) · [Resultados por duración](Tablas.md) · [Proyección del color](Pronostico.md) · [Método y verificaciones](Metodo.md) · [Criterios previos](Protocolo.md)

**Decisión del examen 137. Se conserva Capilar 85 como referencia experimental.** El 136 obtuvo más lecturas, pero introdujo un falso nuevo y cometió más errores grandes en el reto lento. El [dictamen](r137/Dictamen.json) impide promoverlo. No se modificaron las apps de iPhone ni Mac. Los resultados proceden de simulaciones y carecen de validación clínica.

**Límite de uso elegido.** El lector experimental entrega T90 desde la retirada, agrupa de 8 a 10 s y termina la observación. Si no hay evidencia suficiente informa «T90 sin confirmar en la ventana de 10 s» o indica pérdida de seguimiento. No asigna 10 s automáticamente. En las tres pruebas ninguna emisión del 136 ocurrió después de los 10 s desde la retirada simulada. Los CSV conservan las estimaciones internas para estudiar sus errores.

## Qué ocurrió al dejar que el modelo combinara nueve relojes

Se analizaron 1.920 MP4 nuevos de 240 manos sintéticas. Se obtuvo seguimiento en 1.906. Mantuvimos las 14 pérdidas en los denominadores. Las columnas comparan 85 → 136. Un acierto exige error absoluto menor de medio segundo. La precisión entre cifras válidas no cuenta controles ni abstenciones. El error medio es absoluto en segundos.

| Prueba | Cifras válidas / recuperaciones | Cobertura | Aciertos | Precisión | Error medio | Errores ≥1 s | Falsos / controles |
|---|---:|---:|---:|---:|---:|---:|---:|
| General | 83 → 99 / 384 | 21,6 → 25,8 % | 64 → 77 | 77,1 → 77,8 % | 0,302 → 0,311 | 1 → 2 | 1 → 1 / 576 |
| Dentro del general, 6 a <8 s | 9 → 11 / 64 | 14,1 → 17,2 % | 7 → 6 | 77,8 → 54,5 % | 0,349 → 0,493 | 1 → 1 | — |
| Luz y movimiento, 6 a <8 s | 53 → 64 / 384 | 13,8 → 16,7 % | 43 → 50 | 81,1 → 78,1 % | 0,401 → 0,369 | 2 → 5 | 0 → 0 / 384 |
| Deriva de color | 10 → 13 / 96 | 10,4 → 13,5 % | 10 → 12 | 100 → 92,3 % | 0,188 → 0,261 | 0 → 0 | 0 → 1 / 96 |

En el examen general, el candidato anterior 130 fue más preciso que el 136, con 81 aciertos entre 93 lecturas y error medio de 0,275 s. En el reto de luz y movimiento acertó 44 de 55, con error medio de 0,387 s. Los tres motores leyeron las mismas tomas. No se deben sumar las dos primeras filas.

**De dónde sale la ganancia.** En el reto de luz y movimiento, el 136 ganó 13 lecturas respecto del 85, acertó ocho de ellas y perdió dos que el 85 acertaba. En las 51 compartidas pasó de 41 a 42 aciertos. El cambio de cobertura fue de +2,9 puntos porcentuales, con intervalo descriptivo del 95 % de +0,8 a +4,9. El cambio de aciertos sobre todas las recuperaciones fue +1,8 puntos, con intervalo de −0,3 a +3,9. Se remuestrearon manos 10.000 veces. En el grupo lento del general, acertó ambas lecturas agregadas, pero pasó de siete a cuatro aciertos en las nueve compartidas. [Comparación emparejada](r137/Factorial.json).

**Dónde se equivocó.** La detención de la mano 6200019 alcanzó el 89,43 %. En el brazo sin deriva añadida, el 136 emitió 5,06 s. El consenso fue 0,952 y el puntaje de apertura superó el corte por 0,057. El 85 y el 130 se abstuvieron. El mismo control con deriva quedó sin cifra. El otro falso fue compartido, en la mano 6100031 que alcanzó el 89,42 %. No hubo emisiones prematuras. Ambos ejemplos se pueden abrir en el laboratorio. Cambiar el corte a partir de estos casos contaminaría la evaluación.

## La última décima parte del cambio de color

En el grupo general de 64 recuperaciones de 6 a menos de 8 s, antes del límite llegaron 53 al 95 %, 24 al 99 % y 15 al 100 %. Entre las 53 que llegaron al 95 %, la mediana de tiempo adicional desde el T90 fue 0,89 s. En el reto de luz y movimiento llegaron 272, 48 y 0 de 384. Esas proporciones describen las formas elegidas en el simulador. No estiman frecuencias en pacientes. El 100 % es la referencia de reposo simulada. Algunas curvas sólo se aproximan a ella.

**Proyectar ayuda, con límites.** Para las ventanas previas al T90 cuyo destino un segundo después quedó entre 90 y 100 %, el error medio de recuperación fue el siguiente, en puntos porcentuales. Los tres métodos comparten la estimación actual de la red.

| Recuperaciones de 6 a <8 s | Mantener el color | Prolongar la tendencia exponencial | Red con pronóstico |
|---|---:|---:|---:|
| General | 6,91 | 4,44 | 4,82 |
| Luz y movimiento | 5,39 | 2,76 | 3,11 |
| Deriva de color | 5,44 | 3,07 | 3,39 |

La extrapolación simple tuvo el menor error observado en este subconjunto que sólo se distingue retrospectivamente. En el reto óptico la diferencia red menos extrapolación fue de +0,35 puntos, con intervalo por manos de +0,20 a +0,53. En los otros dos bancos el intervalo incluye cero. Cambia el resultado al preguntar desde una ventana fija a los 5,75 s sin seleccionar por el color al llegar. En el reto óptico la red obtuvo 2,89 frente a 3,39 de la extrapolación. La banda nominal del 80 % de la red tenía un ancho medio de 14,15 puntos en esa comparación. Sirve para estudiar tendencias y no resuelve por sí sola una diferencia de un punto. [Bandas, niveles y plazos](Pronostico.md).

## Qué información aporta esperar

Tras la [segunda revisión de Gemini Neon](r136/Neon.md) probamos una intervención exploratoria sobre las señales registradas. De 384 parejas con igual mano y condición óptica, en 232 de 58 manos las trayectorias simuladas aún coincidían al terminar la ventana centrada en 5,75 s. En cada pareja un video cruza el 90 % y otro se detiene. Se compara si el modelo pronostica mayor recuperación en el primero un segundo después. Cada empate cuenta medio punto.

| Centro de ventana | Señal original | Congelar perfil desde 5,75 s | Intercambiar RGB de 13 zonas | Intercambiar referencias de luz |
|---|---:|---:|---:|---:|
| 5,75 s | 50,0 % | 50,0 % | 50,0 % | 50,0 % |
| 6,75 s | 63,1 % | 50,0 % | 38,6 % | 62,5 % |
| 7,75 s | 81,25 % | 50,0 % | 18,75 % | 82,1 % |
| 8,75 s | 89,7 % | 50,0 % | 11,0 % | 89,7 % |

En la última ventana, con señal original, el intervalo descriptivo del 95 % fue 84,7 a 94,0 %. Todos los cruces positivos del reto ya habían sucedido. La señal congelada produjo 232 empates en cada plazo. Al intercambiar solo el color posterior, la preferencia se invirtió. Hay información adicional en el color de esas zonas. Esto mide orden entre dos videos, no precisión de un T90 individual ni identificación de la causa fisiológica. Intercambiar perfiles puede crear combinaciones ópticas artificiales. Además, [dos parejas completas](reto/Colisiones.md) tenían desenlaces diferentes y archivos idénticos. En ambas el 136 se abstuvo para los dos videos. [Datos del intercambio](r137/Intercambio.json) · [Todas las parejas](r137/Gemelos.json).

## Qué conservar y qué descartar

En desarrollo, con 15.698 perfiles de 1.766 manos, se seleccionó el ajuste conjunto de pesos con corrección del sesgo por motor. La admisión elegida combina por mitades el consenso de las redes y un conjunto de árboles. Al cambiar sólo las fechas propuestas en siete pruebas no cambió ninguna admisión. Eso evita un corte explícito por segundos estimados, aunque las señales visuales todavía contienen información temporal. [Pruebas](r135/Pruebas.json).

En las mismas 64 lecturas válidas del reto, con la fecha del 130 hay 48 aciertos y 0,440 s de error medio. Con media uniforme anclada al 130 hay 50 y 0,375 s. Con pesos aprendidos sin corrección hay 50 y 0,381 s. Con la mezcla completa hay 50 y 0,369 s. En las 99 del general el reloj del 130 acertaría 83 frente a 77 de la mezcla completa. **Los pesos aprendidos no demostraron una ventaja consistente sobre el promedio.** Son comparaciones exploratorias con idénticas admisiones. No se seleccionó otro ganador después del examen. [Descomposición](r137/Pesos.json).

El siguiente ensayo debe separar una confirmación persistente observada de la estimación retrospectiva del instante. Mantendría fijas las admisiones de referencia mientras se compara la fecha del 130 con una extrapolación simple y con la red corregida. Para abrir lecturas nuevas exigiría evidencia posterior independiente del pronóstico y evaluaría el riesgo por mano en otra serie intacta. Antes de trasladarlo al teléfono hace falta contrastar con videos reales y referencias independientes.

## Trazabilidad

Se entrenaron 12 redes en seis GPU L4 de Google Cloud con 36.000 pasos. El coste estimado incluyendo esperas fue USD 0,71, con USD 18,06 acumulados estimados desde el ciclo 77 frente al límite de USD 100. No es una factura. Se comprobó el cierre de los recursos temporales. [Auditoría](Nube.json). Se volvieron a procesar 113 MP4 desde archivo sin discrepancias de decisión. El [laboratorio](Panel.html) funciona sin conexión al conservar su carpeta r137. El paquete no incluye datos clínicos ni la reserva 2.1.5.
