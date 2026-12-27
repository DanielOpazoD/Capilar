# Acuerdo y pruebas de desarrollo antes del examen

Fable 5.2 con esfuerzo máximo y Gemini Neon con esfuerzo extra alto revisaron el diseño con los antecedentes de 71. Coincidieron en poner a prueba un cambio de iluminación local alineado con el blanqueamiento de cada mano. Lo incluimos en el criterio de seguridad, aunque una misma señal registrada puede tener causas distintas. Las dos ramas disjuntas son RB y G. RGB aporta otro análisis de esas mismas observaciones. El seguimiento es compartido.

## Qué se descartó

- Siguiendo la idea de Fable se estudia una cota unilateral del déficit al final. Se toma el máximo de los seis cuantiles superiores de las ramas disjuntas y se calibra el exceso del déficit verdadero sobre esa cota por mano en el ajuste de 71. En el desarrollo hay un control perturbado que incluso así parece haber cruzado. Se informa como diagnóstico. También se calibra una banda temporal del error absoluto máximo por mano entre los candidatos cuyo T90 existe. La cobertura de esa banda se mide antes de decidir sobre las cifras.
- Gemini propuso conservar niveles absolutos, contrastes diferenciales y tiempos concordantes. Un promedio con 35 % de RGB, 15 % de RB, 15 % de G, 25 % de la puntuación anterior y 10 % de evidencia de 69–70 dejó pasar controles imitativos con hasta 2,569 puntos. Tras añadir 0,20 de margen solo quedaba una cifra adicional de desarrollo. Al ampliar la tolerancia cromática algunos negativos volvieron a parecer convincentes incluso para las dos vistas disjuntas.
- Se exploraron límites superiores del déficit entre 0,10 y 0,20. Se eligió 0,11 por vista, el extremo conservador que ampliaba los aciertos del desarrollo y seguía rechazando los controles difíciles. Se excluyeron también intervalos temporales sin intersección o con más de 1,8 s en común. Una intersección excesivamente ancha mostró que los relojes podían coincidir sin precisar cuándo terminó la recuperación. Son elecciones empíricas. Todos los casos de desarrollo, incluidos los llamados de seguridad, participaron en el diseño.

## Regla cerrada

1. Solo después de una abstención y de superar el filtro observable inicial de 71, verificar seguimiento, contraste, concordancia temporal y color. Las condiciones exactas están en politica72.py.
2. Para cada vista resumir los tres logit de cruce con 75 % de la media y 25 % del más débil. Exigir signo positivo y limitar la mediana de los tres cuantiles superiores del déficit final. El límite de incertidumbre no define cuándo se cruza. La etiqueta sigue siendo el instante de recuperación del 90 %.
3. Combinar 30 % de RB, 20 % de G, 30 % de RGB y 20 % de la puntuación de 71. El mínimo exigido se calcula sumando 0,20 al mayor entre 1,80 y el máximo de los controles admisibles, redondeado hacia arriba a la centésima.
4. Usar 40 % de la mediana de cinco relojes, 40 % del reloj de 71 y 20 % de la combinación de 69 y 70. Los dos últimos participan también en la mediana. Se estima el T90 al observar 9,90 s y se descartan tiempos combinados fuera de 5,7 a 9,1 s. No hay salida temprana de 72. Esta restricción puede perder cruces al final de la ventana.

Los exámenes nuevos, sus 1.024 perturbaciones y los exámenes históricos no se utilizan para elegir la regla. Se publicarán sus resultados aunque no cumplan el criterio.
