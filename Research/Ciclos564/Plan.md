# Capilar 564–568 · Plan de evaluación

**Objetivo**. Identificar en una toma aislada el primer cruce global del 90 % del pulpejo comprimido desde el comienzo de la retirada. Como máximo se observa hasta 8 s. El tiempo de inicio se detecta en video. Las etiquetas del simulador solo fijan el corte de observación y la evaluación. No se interpreta una abstención como prolongación.

1. Incorporar al laboratorio del iPhone la medición directa de color, sin exigir que se escriba un video. Diferenciar esta señal y la simulación RGB.
2. Probar una referencia individual de las zonas de tejido y su entorno para separar iluminación y cambio local.
3. Entrenar en GPU con evolución temporal, diferencias pequeñas y supervisión auxiliar entre pares. La inferencia usa una toma por vez.
4. Comparar tiempos de detección y pérdida de información al comprimir. Comparar prefijos idénticos y truncar antes de codificar en una prueba específica.
5. Examinar dos series de 64 manos nuevas y un reto de 48 con bifurcaciones en 5, 6 o 7 s. Semillas en lotes564.py. Cada mano aporta llegada, detención y ausencia de blanqueamiento. Las tres codificaciones son mediciones repetidas. La serie de bifurcaciones es un reto separado por su distinta distribución de tiempos. Se mantiene cerrada la reserva 2.1.5.

Comparar con los lectores congelados 562 y 562R en los mismos archivos. Informar el error absoluto medio al obligar a estimar un tiempo aunque falten pruebas, el de las cifras efectivamente emitidas y la cobertura útil. Un acierto requiere cruce ya ocurrido, anatomía compatible y error absoluto estrictamente menor a 0,5 s. Separar tiempos de 6 a 8 s. Mostrar los controles con cifra, anticipaciones, tejido equivocado y pérdidas por archivo. Evaluar incertidumbre por mano. El corte principal es 8 s, las lecturas intermedias no ofrecen oportunidades adicionales para elegir la mejor.

Para promover el cambio en el laboratorio se requieren aciertos lentos adicionales sobre la política conservadora en ambas series, sin nuevos falsos positivos, anticipaciones, errores de tejido ni cifras fuera de tolerancia en los tres paneles. Comparar también el error interno en los mismos cruces. Ninguna mejora sintética activa por sí sola resultados clínicos en la aplicación. Calibrar y congelar las decisiones antes de abrir respuestas del examen. Mantener todos los resultados, incluidos los negativos.
