# Decisión previa a las series 627

El ajuste de los relojes y la clasificación logística utilizan las nueve series FIT de 618–619. La inspección de umbrales incluye también las ocho series CHECK de 620–621. Todas son desarrollo. Las exposiciones gemelas cuentan con peso ½ en el ajuste. Una puntuación logística alta no es una probabilidad clínica calibrada.

- 626T corrige los tiempos de 621 hasta ±0,35 s y descarta los que salen de (0, 8]. Se exige señal válida y reloj anterior finito.
- 626S también veta una puntuación logística r inferior a −0,5. Es posible perder mediciones válidas.
- 627 parte de 626S. Solo puede recuperar una abstención previa si r ≥ 3, la menor puntuación de cruce de las tres redes es ≥ 3 y r + 0,25 × mínimo(media de las tres, menor + 1,5) ≥ 5,25. Este último índice alcanzó 5,055 en el control más convincente del desarrollo. Las redes comparten datos de origen y su acuerdo no implica independencia.
- 626R endurece el rescate a 5,6, con desviación entre relojes ≤ 0,08 s y diferencia entre su media y la propuesta ≤ 0,12 s.
- 626B, solo exploratorio, permite rescatar con r ≥ 2 y la menor puntuación ≥ 1. En desarrollo ya introdujo alarmas.

Se seleccionará entre 621, 626T, 626S, 626R y 627. Cada escenario de 627 debe cumplir cero falsos positivos nuevos por identidad, cero anticipaciones nuevas y un aumento del error absoluto medio en casos comunes de como máximo 0,005 s. Maximizar la media simple de U2 de los dos escenarios y desempatar por menor cambio de error común. Ver seleccion627.py. La selección sobre estas series es experimental. Los intervalos por familia describen candidatos fijos y no corrigen por selección. No reajustar umbrales con estas series.
