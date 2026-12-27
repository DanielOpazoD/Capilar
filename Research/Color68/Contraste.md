# Subestudio exploratorio de contraste final

El primer examen ya mostró que la reconstrucción atenúa la pequeña separación entre dos versiones de una misma mano. Probar un segundo canal escalar sin tocar el RGB reconstruido, la política de lectura ni el T90. La pregunta es si podemos conservar más señal al final con un error de magnitud comparable.

Entrenar con «ajuste» un corrector lineal regularizado de la media de verde y azul relativa al reposo. Penalizar también el error de la diferencia entre las dos evoluciones posibles de la misma mano. El par solo se conoce al entrenar y al puntuar. Para aplicar el corrector basta una imagen de puntos, el reposo y la reconstrucción de esa imagen. No recibe el tiempo, otro video ni el estado verdadero.

Comparar en «limites» cinco pesos de la penalización de diferencias (0, 1, 4, 16, 64) y la red sin corregir. Entre los que no aumenten más de 0,10 niveles el error absoluto medio de la señal final, elegir el de mayor número de pares lentos ordenados correctamente. En empate, menor error de la diferencia, después menor error individual. Congelar antes de evaluar en la réplica independiente. Si faltan zonas excluir el par del diagnóstico. Cada video aporta el promedio entre 9,25 y 10 s según el reloj del simulador, solo para evaluar. No convertir esta diferencia en una medición de cruce. Sin efecto sobre la decisión de Capilar 68.
