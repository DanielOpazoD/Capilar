# Qué aprende la red con deriva de luz

Este diagnóstico usa todas las llegadas, incluso las que el lector rechazaría. Mide el tiempo interno sin recortarlo a ocho segundos. No estima la cobertura ni las falsas alarmas del lector final.

- La comparación entre `control` y `trained` enfrenta las redes individuales 0 y 1 de 631. Comparten familias de entrenamiento, semilla, arquitectura y pérdidas. Solo la segunda incorpora deriva cromática externa. Conviene comprobar también que completaron los mismos pasos de entrenamiento.
- La comparación entre `624` y `631` enfrenta los promedios de tres redes de cada generación. Cambian varios factores juntos. Esta comparación no aísla el efecto de la deriva.

Cada tramo incluye el número de llegadas, los aciertos con error absoluto inferior a 0,5 s, el error absoluto medio y el sesgo estimado menos referencia, en segundos. El tramo límite de 7,5 a 8 s está incluido entre las lentas de 6 a 8 s. El cambio medio y el percentil 95 resumen la diferencia absoluta de tiempos al cambiar de la cámara base a otra exposición de las mismas escenas.

El área bajo la curva ROC compara el puntaje de llegada de cada control con el de todas las llegadas. La separación pareada lo compara solo con la llegada de su familia. Ambos indicadores cuentan cada empate como medio acierto. Las pendientes se resumen aparte. Una copia idéntica a una llegada debe obtener 0,5 en la separación pareada. Estas medidas comparan ordenaciones sin elegir umbrales.

Con las cachés ya calculadas y `entorno.sh` cargado, ejecutar `"$P" -B contraste631.py` para desarrollo. Tras congelar los candidatos, `"$P" -B contraste631.py --examen` genera el contraste de cada réplica y el conjunto de ambas, siempre separado por cámara. Los informes están en `build/ciclos630/contraste631_desarrollo.json` y `build/ciclos630/contraste631_examen.json`.
