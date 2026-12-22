# Revisión externa y decisiones

Se envió una [consulta metodológica](Consulta.md) sin archivos, credenciales, videos ni identificadores personales a los dos clientes locales. Se recibieron dos respuestas de texto. Las propuestas se contrastaron con los resultados del proyecto.

* El cliente de Claude se invocó con `claude-opus-5-6` y esfuerzo máximo. Registró ese identificador en el uso del modelo, además de la advertencia `unrecognized_model`. La versión efectiva no pudo verificarse. Se adoptaron el contraste entre detención, cruce y recuperación posterior, la comparación de relojes de forma y nivel, y la perturbación de testigos. Se mantuvo el T90 del proyecto y no se redefinió automáticamente a partir del primer cuadro visible.
* El cliente de Gemini se invocó con `gemini-4-neon-xhigh` y esfuerzo extra alto. Se incorporaron el contraste entre sentidos del cruce y la ponderación por geometría y apoyo de píxeles. La cámara aporta RGB ya procesado. Sin calibración independiente no asumimos que se conoce la radiancia absoluta ni la orientación anatómica exacta. La señal de los testigos se usa para estimar la deriva.
* La decisión final corresponde al protocolo de evaluación. Los revisores no calificaron películas del examen ni seleccionaron umbrales con los resultados nuevos.
