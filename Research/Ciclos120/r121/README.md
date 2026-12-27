# 121 · El error que no desaparece al promediar

Se ajustó [una regresión lineal](../contraste121.py) con regularización y parámetros compartidos por las trece zonas en 6.968 perfiles. Se contrastó con el 116 en las 3.344 extracciones válidas de 102–107. En 18.266 ventanas con déficit simulado entre 7 y 13 %, estos son los errores medios absolutos de color en niveles de 0 a 255 y la fracción común de la energía del error.

| Método | Error RGB | Fracción común | Aciertos lentos con proyección central | Con proyección conjunta |
|---|---:|---:|---:|---:|
| Color observado con corrección global | 12,771 | 55,9 % | 57 | 66 |
| Lineal | 2,310 | 89,8 % | 76 | 78 |
| Red 116 | 1,349 | 90,5 % | 104 | 100 |
| Color ideal | 0 | No aplica | 387 | 391 |

Cada columna de aciertos usa 446 recuperaciones lentas. Son estimadores internos previos a la decisión de emitir. La fracción común divide la energía de la media espacial del error por la energía media del error de las zonas. Una fracción alta con error total pequeño es compatible con una reducción del ruido local. No identifica por sí sola un problema en el reposo. El paso al 122 consiste en modelar el residuo de cada zona con contexto temporal y comprobar el error conjunto de una mano sin asumir independencia de las ventanas. [Resultados](Comparacion.json) · [Coeficientes](Coeficientes.json).
