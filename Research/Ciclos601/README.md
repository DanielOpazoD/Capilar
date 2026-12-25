# Capilar 601 · Error de tiempo y evidencia de recuperación

[Abrir el visor local](Capilar601.html) · [Resumen por tramo](Resumen601.csv) · [Calibración y resultados completos](Resultados601.json) · [Plan previo](Plan.md)

**El 10 % de margen reconoce 13 cifras adicionales de la cámara en el examen nuevo. Las 13 proceden de recuperaciones de 6 a 8 s.** Sus errores absolutos van de 0,510 a 0,780 s, con mediana de 0,560 s. La cobertura y los tiempos permanecen idénticos. El cambio de criterio por sí solo no demuestra que el reloj haya mejorado.

Se conservan el [lector de referencia 588B](../ModeloActual/README.md), que necesita dos luces moduladas simuladas, y el [lector pasivo 600](../Ciclos596/README.md). La app del iPhone permanece sin cambios. Solo se usaron simulaciones. El inicio de la retirada está anotado y las zonas del pulpejo ya están definidas. No hay validación clínica ni pruebas nuevas de localización del dedo o identificación del instante de retirada.

## Tres preguntas distintas

1. **¿Cuánto se desvió la cifra?** Se compara la cifra con el primer cruce tisular simulado del 90 % desde la retirada, para referencias de hasta 8 s. Se mantienen el error absoluto en segundos, el sesgo, la desviación de los errores firmados, el percentil 90 y el acierto histórico con error inferior a 0,50 s. El criterio adicional exige un error inferior a M = máx(0,50 s, 0,10 × T90 de referencia). A los 6 s admite menos de 0,60 s y a los 8 s menos de 0,80 s. El estimador desconoce la referencia. Una cifra alta no puede ampliar su propio margen.
2. **¿Se recuperó el tejido y llegó a tiempo?** Dos modelos de confianza estiman por separado la distribución entre cuatro desenlaces del simulador. El tejido puede alcanzar el 90 % hasta los 8 s inclusive, recuperarse parcialmente sin llegar, alcanzar el 90 % después o permanecer sin recuperación mientras cambia la señal óptica. La suma de las tres primeras probabilidades representa cualquier recuperación. La primera representa el cruce dentro de la ventana. Ninguna garantiza un error de reloj menor de medio segundo.
3. **¿Qué magnitud tiene el error respecto del margen?** Para un error absoluto e, la pérdida gradual es e² / (M² + e²). El crédito complementario es 100 × M² / (M² + e²). Los errores 0, M y 2M reciben 100, 50 y 20 puntos. Se informa el promedio entre las mediciones y sobre todas las recuperaciones a tiempo, donde la abstención recibe cero crédito. Es un criterio de ingeniería que no asigna valor clínico a un segundo de diferencia.

«Cerca de 8 s» identifica cifras entre 7,2 y 8 s inclusive. Una abstención no implica prolongación. Una cifra en un control sin cruce sigue contando como falso positivo de T90, incluso si el tejido sí se recuperó parcialmente. En los cruces posteriores se conserva la anticipación. Cuando se observa su cruce hasta los 10 s, se calcula aparte cuánto se adelantó el lector. Se usa interpolación lineal a 10 Hz en las trayectorias simuladas o el tiempo programado en Swift. Esas cifras no ingresan en la puntuación temporal de las llegadas a tiempo.

## Examen independiente

Se generaron 47.104 secuencias nuevas en 5.888 familias, cada una con ocho escenas emparentadas. Se separaron 16.384 para ajuste, 8.192 para calibración y 22.528 para examen. Se usaron pesos de las redes ya publicados y la GPU local del Mac. El calibrador y el plan se fijaron antes de evaluar las tres series. La reserva 2.1.5 permanece aparte. Los porcentajes de cobertura usan de denominador todos los cruces de hasta 8 s. El error se calcula solo en los que recibieron una cifra.

| Serie y lector | Con cifra / llegadas | Cobertura | Estricto | Flexible | Error absoluto medio | Falsos positivos / controles | Anticipaciones / tardíos |
|---|---:|---:|---:|---:|---:|---:|---:|
| Principal · 600 | 814 / 1.536 | 53,0 % | 785 | 798 | 0,131 s | 288 / 9.216 | 8 / 1.536 |
| Principal · 588B | 486 / 1.536 | 31,6 % | 483 | 485 | 0,102 s | 17 / 9.216 | 0 / 1.536 |
| Difícil · 600 | 383 / 960 | 39,9 % | 368 | 372 | 0,156 s | 192 / 5.760 | 5 / 960 |
| Difícil · 588B | 266 / 960 | 27,7 % | 262 | 264 | 0,107 s | 6 / 5.760 | 0 / 960 |
| Alternativa · 600 | 9 / 320 | 2,8 % | 9 | 9 | 0,129 s | 32 / 1.920 | 1 / 320 |

Entre las 1.110 cifras de cámara del examen principal hay 814 cruces a tiempo, 152 recuperaciones parciales, 136 efectos ópticos o de movimiento y 8 cruces tardíos. De estas últimas 8 cifras, 3 se adelantaron menos de medio segundo. Las 288 falsas alarmas y las 8 anticipaciones se conservan con ambos márgenes. Los 798 aciertos flexibles representan el 98,0 % de las 814 llegadas medidas, el 52,0 % de todas las llegadas y el 71,9 % del total de cifras que emitió la cámara. El denominador cambia la interpretación.

| T90 de referencia · 600, principal | Cifras | Estricto | Flexible | Error medio absoluto | Desviación de errores firmados | Sesgo medio |
|---|---:|---:|---:|---:|---:|---:|
| Menos de 3 s | 120 / 192 | 117 | 117 | 0,122 s | 0,191 s | +0,088 s |
| 3 a menos de 6 s | 242 / 384 | 236 | 236 | 0,118 s | 0,185 s | +0,043 s |
| 6 a 8 s | 452 / 960 | 432 | 445 | 0,141 s | 0,214 s | −0,019 s |
| Subgrupo 7,5 a 8 s | 126 / 384 | 122 | 124 | 0,141 s | 0,198 s | −0,086 s |

La dispersión aumenta algo en los lentos del examen principal. En la serie difícil, el error medio de 6 a 8 s fue 0,151 s frente a 0,166 s de 3 a menos de 6 s. **Los datos no prueban que el error crezca siempre en proporción al tiempo.** La tolerancia del 10 % sigue como análisis complementario. Cerca del límite, las cifras pueden sesgarse hacia tiempos menores porque la decisión solo permite resultados hasta 8 s. El crédito de 600 en la serie principal es 93,5 sobre 100 en las llegadas medidas y 49,5 sobre todas las llegadas. El crédito se interpreta junto a las falsas alarmas y las anticipaciones.

## ¿Cuándo confiar en las probabilidades?

Para cada lector se ajustó una regresión logística multinomial regularizada y después una temperatura usando familias distintas. En 600 se usan las predicciones de sus 16 redes, la dispersión entre relojes y las señales de color y movimiento. 588B usa su propia trayectoria, sus indicadores ópticos y su decisión. Sus luces se generaron con el modelo físico de la simulación. El lector de cámara no recibe los canales del profesor. Cambia la información observada entre los dos lectores.

| Serie, solo con cifra | Probabilidad media de cruce | Frecuencia de cruce | Error de calibración por intervalos |
|---|---:|---:|---:|
| Principal · 600, 1.110 cifras | 74,5 % | 73,3 % | 3,24 puntos |
| Principal · 588B, 503 cifras | 95,1 % | 96,6 % | 1,91 puntos |
| Difícil · 600, 580 cifras | 72,5 % | 66,0 % | 6,79 puntos |
| Alternativa · 600, 42 cifras | 63,3 % | 21,4 % | 42,95 puntos |
| Cuadros Swift · 600, 131 cifras | 73,3 % | 77,9 % | 4,60 puntos |

El error de calibración (ECE) promedia las diferencias absolutas de predicción y frecuencia por diez intervalos fijos, ponderando por tamaño. En el examen principal la puntuación de Brier del cruce, sobre todas las señales válidas de 600, mejoró en 0,0016 respecto de su indicador original sin calibrar. El intervalo de remuestreo al 95 % para la diferencia fue de −0,00208 a −0,00112 en 2.000 repeticiones por familia. En la serie difícil incluye cero y, restringiendo el análisis a las cifras emitidas, la puntuación empeoró. La prevalencia de cada evento está impuesta por el simulador.

La alternativa incluye 320 pares con observaciones exactamente iguales y diferentes causas. El lector devuelve probabilidades iguales en cada par. Con esas entradas no puede identificar la causa de manera única. Este fallo de transferencia impide utilizar la probabilidad individual para emitir una cifra adicional o extrapolar su fiabilidad a pacientes.

### El ejemplo de la captura y los resultados anteriores

En la familia 5967338, 600 estimó un 82,4 % de probabilidad de cruce para la recuperación completa, un 80,5 % para la que se detuvo al 83,6 % y un 65,0 % para la sombra. 588B asignó 95,3 %, menos de 0,1 % y menos de 0,1 %, respectivamente, y se abstuvo de fechar las tres. Un caso elegido para ilustrar el mecanismo no estima el rendimiento poblacional.

La evaluación retrospectiva de 600 reproduce las 1.403 cifras en 2.560 llegadas, 554 falsas alarmas (312 en recuperación parcial, 242 por cambios ópticos o de movimiento) y 21 anticipaciones. De estas, 11 se anticiparon menos de 0,50 s. El recuento pasa de 1.374 a 1.389 aciertos. En la réplica pasa de 506 a 511. En los cuadros sintéticos de Swift conserva 102 de 240 llegadas, con 29 falsas alarmas de 660 controles. Estas series ya se conocían al diseñar el margen.

## Ejecutar localmente

El visor funciona sin red. El lector se ejecuta desde Research/Ciclos601 con Python 3.12, NumPy y PyTorch. Acepta un JSON de Directa 570 con el instante de retirada en microsegundos o un NPZ de dos luces de 588B. Un MOV corriente carece de esos canales. La opción de auditoría `--referencia-s` admite un T90 externo conocido de hasta 8 s. Sin referencia o sin medición, `evaluacionTemporal` queda en null. Las entradas incompletas quedan sin probabilidad.

```bash
source entorno.sh
python3 -B lector601.py ../Ciclos590/ejemplos/par-identico.json --retirada-us 4000000
python3 -B lector601.py ../Ciclos584/ejemplos/llega.npz
bash reproducir601.sh
```

El script regenera las secuencias, lee los pesos congelados, ejecuta las pruebas y escribe la repetición en `build/ciclos601`, incluido el CSV de predicciones por toma. En un Mac con Metal se puede ejecutar `CAPILAR_597=mps bash reproducir601.sh`. Para incorporar las series retrospectivas se puede usar `bash reproducir601.sh --con-historicos`. Si faltan los datos anteriores, este modo ejecuta [la reproducción de 600](../Ciclos596/reproducir600.sh) en una copia limpia de macOS con Xcode. Otros dispositivos pueden producir pequeñas diferencias de coma flotante.

La ejecución original usó Python 3.12.16, NumPy 2.5.5, PyTorch 2.15.0 y scikit-learn 1.10.0. Solo se necesita scikit-learn para volver a ajustar los calibradores. Tras generar las matrices, `python3 -B confianza601.py` los vuelve a ajustar y sobrescribe el archivo de coeficientes local. Las funciones de entrenamiento solo admiten las particiones de desarrollo y calibración. Para auditar la comparación con los datos originales disponibles, ejecutar `python3 -B evaluar601.py --con-historicos` seguido de `python3 -B visor601.py`.
