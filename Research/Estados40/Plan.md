# Capilar 40 · Plan del ensayo local

Se conserva la definición del T90 desde el inicio de retirada del operador hasta la recuperación del 90 % del color del pulpejo. La fecha de confirmación se registra aparte. La comprobación con el reposo anterior solo puede vetar una cifra. El reloj recibe exclusivamente muestras posteriores a la retirada. La cifra emitida no cambia al prolongar una toma con el mismo inicio y las mismas marcas de tiempo.

## Estados

- Activo cuando falta recuperar más del 10 % y el color sigue cambiando.
- Terminado para este reloj cuando el déficit ha alcanzado o bajado del 10 %, aunque haya movimiento de color residual.
- Estancado cuando queda más del 10 % y la recuperación reciente es mínima durante una ventana sostenida. Describe lo observado. Puede reanudarse.
- Control para la ausencia de señal local y abstención si la identidad, la señal o el estado son inciertos. Solo la confirmación de terminado permite entregar una cifra.

La etiqueta se obtiene de la curva latente hasta el instante evaluado. La referencia operativa de estancamiento es un descenso de como máximo 0,01 de la amplitud en los dos últimos segundos, con al menos dos segundos observados y déficit todavía superior a 0,10. Es una decisión de ingeniería para este simulador. Nunca se etiqueta como estancada una fase que cambia deprisa solo por saber que el caso no acabará recuperándose.

## Aislamiento

Formación con curso de 38, formar de 39 y escuela de 40 (160 familias a partir de 1240001). Se permiten cortes de trayectorias completas exclusivamente para entrenamiento. La selección se hace sobre las manos de ajuste de 38 y riesgo de 39. El banco de examen se genera con semillas nuevas. La extracción y las predicciones de referencia pueden correr por adelantado. El candidato, los pesos y las reglas se fijan antes de abrir la comparación. No utilizar el video personal ni la reserva 2.1.5.

El examen principal tiene 160 manos de 10 a 18 s (40 por tramo de 2 s), otras 80 recuperaciones de hasta 10 s en las mismas familias y 160 controles. Otras 80 manos aportan un control, una recuperación de 18 a 26 s y un estancamiento cada una. Las 32 parejas adicionales simulan una pausa tras la cual una rama se recupera y otra queda estancada. Toda señal hasta el fin de la pausa debe ser idéntica en los dos MP4. Los prefijos comunes también deben producir el mismo estado y la misma decisión. El algoritmo no recibe el identificador, la semilla, el tiempo restante ni la clase del archivo.

## Resultados

Comparación pareada con 38 con confirmación (referencia) y 39C. Intervalos por remuestreo de manos completas. Cortes de 1, 3 y 4,5 s después de T90 y T99, con censura explícita a los 40 s. Informar por corte y por video, error absoluto medio de las cifras y de los cortes comunes, aciertos estrictos por debajo de 0,50 s, errores de 1 s o más, estado estimado, abstenciones y demora. Evaluar los negativos antes de T90 y en controles y estancamientos por corte y archivo. Auditar además el primer cierre en todos los instantes, aun fuera de los cortes comunes. Probar reapertura de MP4 y alteraciones del final. Mantener fuera de las aplicaciones todo candidato que no mejore cobertura y precisión sin aumentar las falsas alarmas. Los resultados describen simulaciones técnicas.
