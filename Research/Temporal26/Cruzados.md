# Examen adicional propuesto en la revisión de Fable 5.2

Sin reentrenar ni recalibrar. Las huellas se guardan antes de simular. Selección primaria para este examen nuevo, 26C por su mayor número de aciertos en la auditoría anterior. Los otros lectores se informan por transparencia. No se cambia el resultado principal de la auditoría 26E.

Se generan 336 escenas independientes con dos T90 que recorren todo el intervalo en orden independiente. Cinco vídeos por escena. Sangre A y brillo B, sangre B y brillo A, nulo con brillo A, nulo con brillo B y sangre A sin brillo. Ruido independiente por vídeo, fase de balance de blancos compartida. En la mitad, sangre y brillo tienen la misma ley temporal con distintas escalas. La otra mitad usa brillo exponencial y sangre no exponencial. El movimiento se extingue antes del retorno a la pose inicial.

* Exigir 100 o más parejas cruzadas leídas y al menos 95 % con el orden correcto. No excluir duraciones próximas.
* Comparar el cruce A con la misma sangre sin brillo, mediana absoluta ≤ 0,20 s. Ajustar por mínimos cuadrados la cifra a una constante, el tiempo de sangre y el de brillo, sólo en cruces con cifra. Remuestrear 10.000 veces por escena. Exigir intervalo del 95 % de la pendiente de brillo dentro de [−0,10, 0,10] y pendiente puntual de sangre en [0,95, 1,05].
* Ningún control aceptado que 25 rechace. Examinar la correlación de las dos salidas crudas con la duración del reflejo sin sangre. Considerar preocupante un intervalo por escenas que excluya cero. Son diagnósticos previos al filtro, no cifras emitidas.
* Exigir límite inferior positivo en la diferencia de proporciones de acierto sobre todas las señales respecto a 25. No perder aciertos por cámara. Sin promoción si falla algún criterio. El ruido independiente aumenta la dificultad y también puede desplazar la cifra. La comparación con limpio incluye ambos efectos.
