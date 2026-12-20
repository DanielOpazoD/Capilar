# Capilar 83 · Protocolo previo al examen

La cantidad objetivo es el tiempo desde el inicio de la retirada del operador hasta el primer 90 % de recuperación de color en el tejido comprimido del pulpejo según el simulador. Solo se observa hasta 10 s. La aplicación y la reserva 2.1.5 quedan fuera.

1. Estimar el desplazamiento del color del tejido recuperado respecto del reposo inicial bajo la luz actual y su escala de error. La supervisión es una película emparejada sin blanqueamiento. Medir su error contra suponer desplazamiento cero, también por nivel de incertidumbre.
2. Separar cambios persistentes y transitorios. Contrastar el RGB diferencial, la densidad óptica aproximada y una proyección en luz lineal. Entrenar con intervenciones conocidas y medir en las detenciones cuánto recupera el componente óptico añadido. Los objetivos incluyen ruido, registro y compresión. No identifican la reflectancia física exacta.
3. Modelar alternativas. Comparar una salida binaria de cruce reciente con estados de pendiente, cruce reciente, cruce fuera de la ventana, detención y ausencia de señal. El estado de una detención se supervisa a partir de su tipo final y es una hipótesis predictiva antes de que diverjan las trayectorias. Contrastar con y sin supervisión óptica en cuatro familias con tres inicializaciones cada una. Una señal débil o hipótesis incompatibles permiten abstención.
4. Fechar el cruce en cada prefijo y contar solo el primer anuncio. Cada ventana cierra entre 0,625 y 9,875 s. La fecha propuesta precede al cierre entre 0,125 y 0,50 s, sin garantías de latencia respecto de la verdad. Verificar que alterar el futuro del perfil no cambia el pasado. El seguimiento de imágenes requiere la película completa. Separar el diagnóstico temprano y el lector híbrido retrospectivo. El híbrido combina las trayectorias con el lector 82B y puede revisar el tiempo al final. El diagnóstico temprano no activa por sí solo la salida principal.

## Desarrollo

La nube recibe solo perfiles sintéticos. Las redes usan las 720 manos históricas, 90 del ajuste de 82 y 30 impares de su prueba. Se elige el paso con 100 manos históricas y las 30 pares. El selector de 83 usa 3.276 perfiles históricos de 80 y 81. La calibración usa 1.308 de testigo, desafío y réplica de 82. Algunos lectores heredados ya vieron datos de desarrollo. Ninguno se evalúa como evidencia de transferencia. La política se fija antes de abrir los resultados del examen. Se permite generar y extraer los MP4 de antemano.

## Examen y decisión

Comparador 82B, mismo perfil. Dos brazos de 48 manos nuevas cada uno. Cuatro películas positivas y seis controles por mano. Una cifra es falsa cuando se anuncia antes del cruce o en una película sin cruce. Una válida acierta si el error es estrictamente menor de 0,50 s. Incluir rechazos en el denominador de cobertura. Estimar incertidumbre con 10.000 remuestreos de manos estratificados. Informar cambios por identidad sin compensar falsos nuevos con falsos eliminados.

Exigir al híbrido más cifras válidas, más aciertos, error absoluto medio no mayor y proporción de aciertos entre válidas no inferior, tanto globalmente como desde 6 s. Exigir más pares lentos acertados con y sin rebote, sin perder pares globales. Exigir cero falsos nuevos tanto en el examen como en el desafío independiente de 24 manos con reflejos móviles simétricos en positivos y negativos. La ausencia de falsos en una muestra no prueba riesgo nulo. Separar explícitamente los resultados del reloj temprano, incluidas todas sus falsas alarmas y el desafío adicional de perfiles generado por código independiente. Ningún resultado autoriza uso clínico.

### Réplica adicional fijada antes de conocer la calibración

En otras 96 manos (3740001–3740096) repetir el diseño de 82B y el lector congelado sin recalibrar. Se incluyen 192 videos positivos con T90 entre 6 y 9,5 s, con y sin rebote, y 384 controles. Aplicar las mismas condiciones que en lentos, incluidos pares y falsos por identidad. Informar por separado sin rescatar un resultado negativo del examen principal.
