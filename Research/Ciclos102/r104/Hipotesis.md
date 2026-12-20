# 104 · Rectificar fechas y retirar cifras contradictorias

En 103 hubo un nuevo acierto que subió el error medio. Para que el rendimiento mejore de forma conjunta ensayamos la revisión de las cifras existentes. Las dos falsas del 85 en 1.440 controles de calibración provienen de una sola mano. No entrenamos una regla con esas dos etiquetas.

Siguiendo a [Neon](Neon.md), la abstención sobre una cifra heredada exige evidencia positiva de déficit persistente. Añadimos tres objetivos por instante, con déficit mayor del 10 % y persistencia continua por encima del 10,5 y del 11,5 %. Se protege cualquier T90 heredado superior a 8,5 s. Se exige contradicción sostenida hasta el final y ausencia de evidencia de cruce previo. Se desactiva la retirada si en calibración elimina una cifra válida.

En calibración, el reloj corregido de 82 funcionó mejor en tiempos breves y el último estimador causal de 102 en tiempos largos. Probamos rectificar la fecha inicial del 85 con el primero antes de 6 s y con el reloj causal de 104 desde 6 s. Se comparan tres ponderaciones y el original. Se excluyen grandes desacuerdos. La revisión no puede añadir cifras en este ciclo.
