# Revisión de diseño con Gemini Neon

Se consultó a Gemini 4 Neon con esfuerzo xhigh, mediante la [consulta](Consulta.md) y sin compartir archivos ni imágenes. La revisión recomendó contrastar el movimiento de bordes opuestos con un cambio cromático concordante, desconfiar de las dos referencias de iluminación, comprobar las consecuencias de truncar físicamente las películas y evitar atribuir al momento del cruce la información del final. También propuso un único horizonte de medio segundo y postergar el entrenamiento.

## Decisiones

* Se comparan los bordes mediante la primera componente angular de luz y color, junto a la coherencia de signo entre zonas. Son indicadores de asimetría, sin atribuir cada cambio a una causa única.
* Se mantiene color directo además de los contrastes con halo y falange. Ambos testigos pueden estar contaminados. Se estudia la ponderación aprendida por separado del tratamiento geométrico.
* Se prueba el plazo fijo de medio segundo en las mismas tomas que la regla adaptativa. Los plazos son ventanas de revisión de un video completo. Tanto el candidato temporal como el registro de imagen y la red 236 pueden depender de imágenes posteriores. Se prueba por separado el efecto de recortar el archivo.
* El entrenamiento en GPU queda restringido a perfiles sintéticos anteriores. Las nuevas secuencias híbridas se estudian localmente y quedan fuera del aprendizaje del lector temporal. Se conserva la posibilidad de pausas y se evita inferir que una curva deba ser siempre cóncava.

La consulta fue crítica del diseño. Las decisiones de implementación, seguridad y evaluación son responsabilidad de este proyecto.
