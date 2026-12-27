# Decisión previa a la apertura de 418

Se elige el conjunto de dieciséis redes, con estimación fina procedente de ocho. La [política de lectura](politica418.py) se fija antes de calcular predicciones en examen, réplica y velocidad. El T90 sigue contando desde el primer movimiento de retirada y cada confirmación espera 9,90 s de observación. Es una lectura retrospectiva. Se usa una cifra antes de ocho segundos. Desde ocho se conserva la categoría prolongada cuando se puede confirmar.

* Para una medición anterior se comprueba de nuevo el cruce. Se rechazan las lecturas con evidencia de pérdida óptica y respaldo débil simultáneamente. Se revisa el tiempo si las dos estimaciones condicionadas están más de medio segundo por encima de la cifra y su media la supera en más de un segundo. La cifra revisada combina 80 % de esa media y 20 % de la cifra anterior.
* Una nueva cifra exige seguimiento, evidencia frente a detención, concordancia del cruce, baja dispersión y un perfil con poca variación espuria. La distancia al 90 % debe quedar al menos 2,5 puntos por debajo de cero incluso al sumar una desviación entre las redes. Se comprueba por separado el lado del corte. Se limita el riesgo de pérdida y la corrección de luz. Ninguno de estos valores representa certeza clínica.
* Para aceptar un nuevo prolongado tienen que coincidir la estimación de perfil y dos distribuciones de tiempo. Se pide déficit al segundo ocho, recuperación al final y baja pérdida estimada. Las réplicas sin uso directo de pérdida o de déficit mantienen la representación interna aprendida. Son diagnósticos de sensibilidad de la decisión.
* Todos los límites se eligieron en desarrollo. Las variantes de forma y residuo se informarán aunque empeoren. No se selecciona otro ganador después del examen.

## Qué se descartó

[Contraste 416](contraste416.py) ajustó un predictor de cruce, lado y desviación del reloj con regularización y verificación dejando fuera sucesivamente cada banco. La partición afecta al ajuste adicional, algunos componentes anteriores ya conocían datos de desarrollo. En los tres bancos el ajuste del reloj completo elevó el error medio interno de 0,526 a 0,576 s, de 0,482 a 0,586 s y de 0,620 a 0,730 s. Empeoró también el error cuadrático de probabilidad de lado en los tres. La [regla inicial](alternativas/inicial.py) añadía siete falsas alarmas usando las predicciones de los pliegues. El ajuste no se usa en el lector final. Se probaron mezclas simples y condiciones basadas en dispersión, rival, ruido, estabilidad y pérdida. Se eligió limitar los cambios de tiempo a discrepancias grandes. Es exploración con selección de umbrales, no validación.

## Desarrollo abierto

| Banco | Cifras 6–<8 s, 412 → 418 | Aciertos | Error medio, s | Prolongados | Falsas alarmas |
|---|---:|---:|---:|---:|---:|
| 400 | 52 → 55 | 35 → 36 | 0,404 → 0,411 | 3 → 6 | 8 → 8 |
| 406 | 28 → 31 | 24 → 27 | 0,292 → 0,280 | 1 → 2 | 3 → 3 |
| 412 | 43 → 44 | 32 → 34 | 0,526 → 0,412 | 1 → 1 | 10 → 9 |

La mejora del error se concentra en 412. En 400 el error agregado sube. En estos bancos no aparece una falsa alarma o confusión de lado adicional frente a 412. [Recuentos de desarrollo](Desarrollo418.json). Para proponer una promoción se aplicará el [plan](Plan.md) solo al banco nuevo.
