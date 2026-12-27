# Iteración 27B · Decisiones antes de medir el reto

Los 54 falsos positivos de la intervención con luz de color en la punta motivan una segunda iteración. El examen y la interferencia de 27 quedan cerrados. Su reevaluación con 27B será retrospectiva. No se usan para entrenar, ajustar pesos, elegir cortes ni seleccionar la versión que informar.

Construir un veto a la lectura 27. Las entradas adicionales serán el color diferencial en el pulpejo respecto a la falange, el contraste espacial del centro con el anillo exterior y la dirección del cambio de color tanto en logaritmos como en intensidad aproximadamente lineal. Evaluar cuánto se comporta como una fuente local aditiva de un mismo color y cuánto varía entre parches y en el tiempo. El veto jamás agrega lecturas ni desplaza una cifra.

- Aprendizaje en 320 escenas con dos variantes por escena, con y sin recuperación bajo el mismo foco coloreado, más el estudio de 27.
- Selección del corte sólo en otras 144 escenas con foco, control negativo y pulpejo sin foco. Usar el percentil 2 de puntuación entre las señales que ya admite 27. Informar además el percentil 10 como referencia de un veto más estricto. El primero es el principal.
- Reto nuevo de 240 escenas independientes con tres variantes cada una. La mitad cambia de forma de foco y amplía el intervalo de colores. En la mitad del total los tiempos y formas de la luz y del relleno coinciden. No usar etiquetas, ajustes de cámara o posiciones verdaderas en la entrada del clasificador.
- Comparar por escena los falsos positivos evitados, las lecturas y los aciertos perdidos. Meta de ingeniería de reducir los falsos positivos al menos a la mitad y sacrificar como máximo el 5 % de los aciertos de 27. Informar ambas magnitudes, también si no se cumplen. El veto sigue siendo experimental.
