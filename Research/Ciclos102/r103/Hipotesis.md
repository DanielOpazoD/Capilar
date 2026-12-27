# 103 · Separación del cambio difuso y del residuo óptico

En el caso histórico, el voto de la red 102 llegó a 0,914 ante la detención con deriva y a 0,365 ante la idéntica detención sin deriva. Aunque la regla evitó la cifra, la representación sigue siendo vulnerable. En laboratorio solo añadió un acierto de calibración y ninguno en su lote.

En 103 predecimos la variación RGB difusa y el resto del cambio observado tras corrección periférica. Se penaliza tanto el error de las dos ramas como el error de su suma. El resto puede contener ruido o errores de registro. No es una medición física de la iluminación. Dos familias solo dejan pasar el color difuso al reloj. En las otras se incorpora el componente del residuo transversal al color inicial con proyección regularizada, inspirada por [Neon](Neon.md). No imponemos que toda perturbación sea perpendicular a la recuperación.

Para evitar que la mera presencia de una deriva identifique a los controles, durante el entrenamiento transferimos las diferencias de perfiles entre gemelos con y sin perturbación a otras manos de cualquier estado. Esta intervención sobre descriptores es aproximada. El reto independiente la evalúa sobre MP4 completos. Medimos el cambio del voto en pares detenidos y la cobertura final.
