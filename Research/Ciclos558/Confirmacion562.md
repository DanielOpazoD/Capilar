# Confirmación suplementaria con dos segundos más

Antes de examinar las 104 manos nuevas, la regla de decisión principal quedó fijada en Ajuste561.json. No emitió cifras lentas en el conjunto de margen. Los cortes principales, el filtro, la definición del acierto, el límite de 8 s y las decisiones sobre promoción permanecen sin cambios.

Se registra como análisis exploratorio **una única comprobación a los 10 s**. La hipótesis es que el cambio de color que continúa después de 8 s permite distinguir una curva que realmente cruzó de una que se detuvo. Solo se permite confirmar un tiempo que la rama de 8 s ya había calculado. No se corrige esa cifra mirando la cola. No se cuentan como aciertos los cruces entre 8 y 10 s. Ningún resultado de esta comprobación se suma a la cobertura principal.

Para aprender esta comprobación se usan las curvas del lote de desarrollo de 320 manos. Las 152 manos de ajuste y las 64 de margen se usan para vetar puntuaciones peligrosas. La auditoría geométrica disponible cubre la ventana de medición de 8 s. La estabilidad geométrica durante los dos segundos de comprobación se puede estimar por seguimiento, pero carece de la misma auditoría completa. La rama suplementaria no es elegible para promoción. La comprobación usa tejido y falange, además del análisis de iluminación ya hecho en los primeros ocho segundos.
