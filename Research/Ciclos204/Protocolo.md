# Protocolo 204–208 para el examen 209

La unidad es una película. Se conserva T90 desde el inicio de la retirada del operador, con lectura retrospectiva de 9,9 s desde el inicio estimado y salida agrupada desde los 8 s. Se calcula el error antes de agrupar. Un anuncio en un control o antes del cruce real cuenta como falso positivo. El acierto requiere un error absoluto inferior a 0,50 s. Se registra por separado todo error de 1 s o más.

La cobertura divide las mediciones válidas por las recuperaciones con cruce, incluidas las que perdieron el seguimiento. La precisión temporal divide los aciertos por las mediciones válidas. Un rechazo no es un acierto de tiempo.

## Regla para avanzar

* Cero falsos positivos en el principal (240 manos), en frontera (64), en la regresión del 185 (48) y en la repetición del 203 (240). Se muestran las cuatro evaluaciones por separado. Las dos últimas son comprobaciones históricas.
* En el principal, superar al 202 en cobertura y precisión temporal. Igualar o mejorar cifras válidas, aciertos y precisión del 178, 190, 196 y 202 y superar al 178 en las tres. No aumentar el error absoluto medio ni los errores grandes respecto a esos cuatro modelos. El 30 % de cobertura es un objetivo adicional.
* En el reto lento igualar o mejorar aciertos y errores grandes respecto a 178, 190 y 202. Informar los cambios emparejados por mano, incluidas las pérdidas, con 30.000 remuestreos bayesianos estratificados por banco.
* Congelar antes de examinar. No seleccionar un brazo alternativo con los resultados. Se mantiene la aplicación actual. Ninguna observación de este estudio acredita validez clínica.

## Hipótesis y límites

1. La banda del déficit de color se ajusta en la campaña 167 al máximo de los errores normalizados en cinco ventanas finales por mano. Meta empírica del 90 %. Se informa anchura, cobertura en perfiles con trayectoria conocida y error absoluto. El objetivo ponderado hacia el umbral puede sesgar las estimaciones. No se atribuye la cobertura de esa banda a la fecha.
2. Las dos referencias de iluminación permiten aislar cambios locales. Se incorpora la variación al excluir sucesivamente cada zona de las trece. Es un descriptor auxiliar. El diseño factorial compara el bloque espacial adaptativo completo frente al fijo.
3. Todas las redes estiman detenciones entre 85 % y menos de 90 %. En la mitad se aumenta el coste de confundirlas con recuperaciones, cruzando el factor espacial con el de coste. Dos réplicas por combinación. Comparación de probabilidades por error cuadrático de Brier y de fechas por error absoluto entre positivos con perfil antes de abstenerse. La señal de proximidad es una clase auxiliar, no una probabilidad fisiológica.
4. Las recuperaciones nuevas y las heredadas deben superar el mismo control de cruce. Se elige la política en desarrollo penalizando fallos de tiempo y errores grandes y exigiendo cero falsos allí. Comparar incorporaciones, retiradas y medidas comunes. El lector solo recibe la película de interés.
5. Prueba independiente en la frontera con tres detenciones por cada cruce. Se cuentan manos, no réplicas como observaciones independientes. Los controles visualmente idénticos permanecen en el denominador. Discernibilidad de los píxeles y clasificación del lector se evalúan por separado.

Entrenamiento en 125, 131, 137 y 192, selección en 143. Desarrollo en 149, 155, 161 y 167 con exclusión de una campaña por turno para los nuevos ajustes. Los motores previos ya usaron estas campañas. Se excluyen de todo ajuste la reserva 2.1.5 y exámenes anteriores. El caso histórico de 203 motivó la hipótesis, por lo que resolverlo solo sería evidencia de regresión.

## Análisis de observabilidad complementario

Tras la auditoría de píxeles, antes de abrir las decisiones del 208, se agrega una comparación exploratoria. Se aplica el registro 198 y el riesgo 200 ya congelados, sin recalibración, a las 64 manos de frontera. En manos con las cuatro trayectorias disponibles se cuenta cuándo la probabilidad acumulada del cruce verdadero supera en más de 0,000001 a la mayor de los tres controles. Se compara en el T90 verdadero y a 0,125, 0,25, 0,5, 1 y 2 s después y al final. Se contrasta con la primera diferencia de un píxel y con cambios sostenidos de rojo menos verde en toda la imagen. La clasificación relativa usa los cuatro videos y el T90 programado solo para la auditoría. El anuncio individual utiliza el límite histórico, con filtro de seguimiento sobre el video completo. Se verifica que alterar entradas futuras del atlas no cambia las probabilidades ya emitidas. No se incorpora esta rama al 208.
