# Óptica y resolución del cruce · Capilar 2.1.11

Referencia 2.1.10, compilación 26 (`3e53cb1`). Se conserva el pulpejo, el T90 observado, su intervalo y el origen en el primer movimiento de retirada. Una lectura ambigua por iluminación se puede vetar solo al final, sin probar un vecino. Un rechazo previo no puede reaparecer. Una nueva cifra requiere la misma región y el mismo cruce que el intervalo de referencia.

Para desarrollar se permiten las simulaciones ya vistas de Identidad, incluida la confirmación de 2.1.10, y el doble destello de Seguimiento 0402. Se dejan fuera la reserva 2.1.5, las respuestas del observador y los vídeos particulares. Se revisan de forma privada después del desarrollo únicamente los vídeos ya evaluados del piloto y la grabación individual, sin incorporarlos a las métricas.

## Prueba independiente

Fijar el motor candidato en Git antes de unir sus predicciones con la referencia programada o consultar los resultados del lote. Cada vídeo tiene una semilla diferente. Usar los mismos archivos en los dos motores. Si se modifica una regla después de abrir un lote, conservar el resultado anterior y exigir un lote diferente.

- 480 maniobras de la distribución general, la mitad lentas de 5,1 a 9 s. Variar exposición, color, textura, curva, reposo y compresión del archivo.
- 240 maniobras lentas con varios dedos y contraste desigual inducido, encuadre estable, grabación larga y poca compresión. Informar por separado porque no representan la captura cotidiana.
- 80 vídeos que terminan antes del T90. Ninguna cifra nueva. Verificar el cruce original de todas las lecturas comunes.
- 800 controles. 400 de la mezcla habitual de artefactos y 400 de luz local de espectro difícil, con y sin vecinos. Cualquier lectura, incluido un intervalo, cuenta como falso positivo. No se compensan los errores nuevos con los corregidos. Separar la prueba de estrés de la mezcla habitual. Las condiciones ópticas de ambos grupos pueden solaparse con las maniobras positivas.

Se compararán cifras, intervalos, rechazos, pérdidas, error absoluto visible e interno, errores superiores al mayor entre 0,15 s y 5 % de la referencia, e identidad por trayectoria. Restar del T90 programado el tiempo entre liberación y primer cuadro de retirada. Distinguir guantes, presencia de vecinos, estratos y tiempos a partir de 5 s. Requerir cero nuevos falsos positivos, cero cifras nuevas fuera de margen, conservación de las cifras previas y de las lecturas completas válidas, sin cambiar el reloj, la región o la banda. Para acreditar la ganancia en lentos, más cifras en ese grupo sin aumento del error absoluto medio puntual general ni del grupo lento. Exigir también el rechazo de ambos fallos ópticos históricos. Si una rama de mejora falla, podrá distribuirse solo la otra tras comprobar por separado sus criterios. No extraer conclusiones clínicas.

## Revisión previa a abrir el lote

La primera regla óptica (`7d1d064`) retiró los dos controles conocidos, pero también suprimió un intervalo previo en una comprobación local. Esta observación forma parte del desarrollo. No se han consultado respuestas, tiempos de observadores ni etiquetas de nuevas repeticiones. La comparación local no es una prueba de generalización. El lote de 1.600 casos permanece sin puntuar.

Para la regla final, el patrón espectral aislado se registra como aviso. Para excluir una lectura se exige además ausencia de meseta por la cola, repetición excesiva del color o variación excesiva de la referencia óptica. Se reutilizan los mismos indicadores de 2.1.10. Para el patrón se exigen al menos tres zonas concordantes tanto a 0,38 como a 0,76 s de referencia final. El retraso de despeje debe superar 0,20 s, la duración registrada desde la retirada debe ser al menos tres veces el cruce y deben faltar un ajuste reproducible y la confirmación de la meseta. Para separar las dos condiciones, una curva sin ajuste puede tener una cola localmente estable. Registrar cuántas lecturas mantienen el aviso.

El contraste temporal adicional se permite únicamente si el intervalo de origen tiene contraste desigual como única limitación, es estable y ya pasó los controles de identidad, seguimiento, fracción oculta y repetibilidad de las seis parejas de zonas. Nunca se aplica si la codificación se calificó de insuficiente. Desde un cruce de 5 s, comparar los extremos de las repeticiones, dos series de bloques de 120 ms, las cuatro zonas y el canal verde de ambas diagonales. Sumar el tiempo del cuadro del cruce, la diferencia con el ajuste, la pausa de color más prolongada, el peor cambio por submuestreo y el mayor entre el error de zona y el del verde. Exigir que la suma quepa en la tolerancia interna previa. Se conservan el cruce y su intervalo. Los indicadores comparten imágenes y no son estadísticamente independientes.

Congelar las dos variantes y ejecutar ambas sobre la misma prueba, sin abrir los resultados antes del cierre. Es la segunda la que se evalúa para distribución. Conservar el resultado de la primera. Las nuevas lecturas imprecisas o un único nuevo positivo impiden declarar cumplido el objetivo aunque baje el promedio. Informar por separado el rendimiento de la luz inducida. No seleccionar variantes con este banco.

## Réplica tras la primera evaluación

Las dos variantes de `prueba` perdieron el intervalo 0948. Ambas dejaron pasar 0273 y 0887, controles de luz que ya engañaban a 2.1.10. En este lote las seis cifras adicionales fueron correctas. Se conserva el informe fallido. A partir de esta observación el lote se usa solo para desarrollo.

Para el candidato de réplica se añade una condición al veto. El control vecino debe haber variado según el indicador ampliado existente de 2.1.10 (`FollowUp.variable`). La falta de datos en el control conserva el intervalo. Se registra el número de sectores con patrón RGB compartido en todas las lecturas posibles. Desde tres zonas se avisa incluso si hay ajuste estable. Este aviso puede darse en recuperaciones válidas. Una cifra preexistente conserva el aviso, una promoción por bloques requiere un contraste RGB disponible y menos de tres votos. Se exige recuperar 0948, advertir en 0273 y 0887, y mantener el rechazo de los dos falsos intervalos históricos.

Se comparará con 2.1.10 en las mismas 1.600 tomas de desarrollo y por separado en `replica` con otras 1.600 semillas prefijadas. Aplicar todos los criterios originales a la réplica, incluidos los dos errores medios y la conservación de las lecturas de maniobras completas. Contar los avisos por tipo de caso sin descontarlos de los falsos positivos. No se consultarán las predicciones de réplica antes de fijar el motor en Git y completar ambos lotes de predicciones de la réplica.
