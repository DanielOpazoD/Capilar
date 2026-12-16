# Ronda 18 · criterios previos a la comparación

Referencia congelada b9945a2. Probar la presentación móvil sobre macOS. Sin usar la reserva 2.1.5. Prueba de desarrollo local, sin instalación.

- Nueve lotes de 400 con recuperación lenta de 5 a 10 s, de ellos tres con movimiento, ruido y compresión añadidos. Otro lote general de 800. Separar completos, cortes y controles. Las semillas de generar.py se fijan antes de contrastar con las etiquetas. El simulador es compartido, por lo que estos lotes no constituyen validación externa.
- El valor objetivo es t90_visible. Una lectura falla si el peor error del cruce o de su redondeo a dos decimales supera max(0,15 s, 5 % del objetivo). Contar cualquier intervalo o cifra en controles como falso positivo. Informar los cortes por separado.
- Solo simular la promoción de PointSupport congelado, respetando el veto móvil de reflejos. Exigir cero nuevos falsos positivos, cero cifras extra erróneas o en cortes, conservar todas las cifras previas, al menos 60 extras en lentos con límite inferior exacto bilateral al 95 % de aciertos ≥90 % y error medio absoluto sin aumento. Cualquier cambio de presentación requiere revisión independiente y decisión de Daniel.
- Aceptar una optimización si conserva los resultados, motivos de rechazo y hash de cada CSV y reduce el tiempo en comparación alternada sin un aumento apreciable de memoria. Medir en un proceso a la vez, después del calentamiento. No extrapolar tiempos al teléfono.
