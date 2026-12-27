# Decisión de Capilar 412 antes de abrir las dos pruebas

Se usa el promedio de las 16 redes. Se comprueba el cruce y la persistencia al final de la toma. La estimación de lado combina la masa de la distribución completa a partir de 8 s, el clasificador de estado y la masa histórica de 406, con pesos 0,55, 0,25 y 0,20. Son puntuaciones correlacionadas. No se interpretan como probabilidades clínicas.

La [política](politica412.py) aplica la comparación de 411 a las respuestas heredadas y a las tomas recuperadas. Exige superar 0,45 o 0,80 respectivamente. En las segundas requiere probabilidad de evento mayor de 0,95 en la red nueva, respaldo de 406, poca dispersión y señal de recuperación al final. Mantiene la cifra de 406 si supera la revisión y está en el lado correcto según el modelo. En estas lecturas el error en común será idéntico por construcción. En nuevos casos cortos combina el reloj anterior condicionado a menos de ocho segundos y la mediana completa de las dos generaciones. Los tiempos de confirmación de 412 utilizan la ventana completa, incluso al confirmar una lectura anterior.

## Alternativas consideradas

En los bancos abiertos de 400 y 406 se probaron mezclas de probabilidades, mínimos por red, cambios del peso del tiempo previo y combinaciones de confianza y dispersión. Se ensayó también una [regresión regularizada](alternativas/fusion410.py) de los dos lectores y el contraste óptico dejando manos fuera en ocho pliegues. Al seleccionar con confianza alta se sacrificaban demasiadas cifras y las estimaciones se concentraban en el centro del intervalo. No se incorpora esa regresión a la decisión.

En la [primera política](alternativas/inicial.py) se daba mucho peso a la mediana nueva. En 400 se pasó de 34 a 16 aciertos en 6 a menos de 8 s y en 406 de 25 a 10. Hubo 4 y 1 falsas alarmas. El coste en aciertos fue excesivo. La alternativa elegida conserva más lecturas.

| Banco abierto | Lector | Cifras de 6 a menos de 8 s | Aciertos | Error medio | Prolongados correctos | Falsas alarmas |
|---|---|---:|---:|---:|---:|---:|
| 400 | 406 | 51 | 34 | 0,412 s | 2 | 9 |
| 400 | 412 | 52 | 35 | 0,404 s | 3 | 8 |
| 406 | 406 | 29 | 25 | 0,292 s | 1 | 3 |
| 406 | 412 | 28 | 24 | 0,292 s | 1 | 3 |

En los 9.704 históricos hasta 400, incluyendo entrenamiento, se pasó de 484 a 489 respuestas útiles y de 30 a 25 falsas alarmas. Las cifras entre 6 y menos de 8 s subieron de 461 a 473 pero su error también aumentó de 0,394 a 0,405 s. Antes de 6 s se perdieron nueve aciertos. Los umbrales se eligieron observando resultados de desarrollo. Se publican los [recuentos](Desarrollo412.json) y la [extensión](Extension410.json). El examen de 48 manos y la comprobación de velocidad de otras doce quedan reservados para valorar la decisión ya fijada. Las variantes de sensibilidad no son candidatas sustitutas.
