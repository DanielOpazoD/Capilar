# Regla cerrada de Capilar 334

La evaluación conserva los criterios de [Protocolo.md](Protocolo.md). A los dos bancos previstos se suma un reto de 48 manos nuevas de la serie 279. En cada escena se simulan 7,7 s, 8,3 s y dos detenciones al 89 y al 89,5 % con intercambio de trayectoria. Cuenta para seguridad. Se describe además cuántos pares se ordenan correctamente, se separan al menos 0,3 s y aciertan a la vez el tiempo y el lado en ambas versiones. Una cifra fija de 8 s podría acertar muchos tiempos a menos de medio segundo sin distinguir una sola pareja.

## Selección previa al examen

Los perfiles disponibles para el segundo nivel se distribuyeron en 763 manos para ajustar, 495 para comparar y 507 para calibrar. La selección por mano separa todas sus variantes. Se conservaron 20 de 216 configuraciones de ampliación sin falsas alarmas adicionales ni errores grandes adicionales en ajuste o comparación. Los límites elegidos fueron 0,975 para el indicador de cruce, 0,78 para la calidad de la fecha, desacuerdo menor de 0,45 s y escala estimada inferior a 1 s. Se mantienen las barreras ópticas de regla334.py, incluido el veto por luz de 316 para fechas desde 3 s. Los grados de confianza son puntuaciones de modelos, sin interpretación como certeza clínica.

- La fecha previa se corrige en la región lenta con el 65 % de la corrección robusta, acotada antes de ponderar a ±0,48 s. Para nuevas admisiones se corrige la mediana de seis redes. Se conservan las otras dos como referencia. En comparación se pasa de 435 a 474 fechas válidas y de 402 a 425 aciertos conjuntos. Esta mejora es exploratoria y está sujeta a selección.
- Se exige acuerdo de la fecha y del clasificador con puntuación ≥0,65 o ≤0,35 en la zona de interés. Se puede reconocer una recuperación y abstenerse de afirmar de qué lado terminó. Se auditan todas las fechas internas. Las cifras externas se limitan a 8 s.
- Se calibra con el máximo error normalizado por mano en cada tramo. Se emplean 102 manos con lectura antes de 6,2 s y 105 después. El intervalo estima incertidumbre temporal entre lecturas admitidas. No cubre la posibilidad de que no hubiera recuperación. No se deduce el lado de los extremos del intervalo.
- El análisis es retrospectivo. La regla conserva la hora de emisión histórica para penalizar cruces prematuros incluso si la corrección consulta imágenes posteriores. Se permiten hasta 9,9 s desde la retirada para encontrar evidencia. No se afirma una latencia en vivo.

El examen completo suma 1344 archivos de 240 manos. Las versiones emparejadas no representan personas independientes. La regresión histórica abarca 50 400 registros. El modelo experimental se evalúa sin modificar el T90 de uso habitual de la aplicación.
