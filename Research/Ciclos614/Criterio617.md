# Criterio antes de evaluar las familias de 618

Uso de 612 y réplica R como desarrollo ya abierto. Los logits se interpretan como ordenación interna. Su escala depende de las redes y la mezcla simulada.

* 617T corrige el tiempo hasta ±0,25 s, dentro de (0,8]. 617S añade un veto por puntuación conjunta inferior a −0,85. Ninguno incorpora cifras donde 612R se abstuvo.
* 618 añade posibles recuperaciones antes de 7,85 s si el residual absoluto final de ambas reconstrucciones es inferior a 0,025, el nuevo y antiguo reloj neuronal quedan a menos de 0,24 y 0,32 s del combinado respectivamente, la puntuación es mayor de 3,5 y las tres redes espaciales superan 5. Son verificaciones correlacionadas. En desarrollo la peor confusión por puntuación entre los descartados alcanzó 3,368.
* 617B explora relajar estos dos últimos cortes a 2 y 0. Es diagnóstico y no se selecciona en este experimento.

Comparar con 612R en el conjunto principal. Exigir cero alarmas nuevas y cero anticipaciones nuevas tanto en el total como en el reto aparte de adaptación. Exigir que el error absoluto medio en las llegadas comunes disminuya en el total. Entre los elegibles (618, 617S, 617T y 612R de reserva), elegir el de mayor U2 global. Empates por menor error común. U2 toma el porcentaje de aciertos estrictos menos el de cifras incorrectas entre llegadas y resta el doble de la suma de las dos tasas de alarmas. El peso es una preferencia de investigación. Publicar también la sensibilidad a pesos 1 y 4, el rendimiento cerca del límite y los retrocesos. Se permiten pérdidas locales. No ajustar por resultados de 618.
