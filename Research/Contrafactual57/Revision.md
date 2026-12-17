# Revisión de diseño

Se consultó a Fable 5.2 con esfuerzo máximo y a Gemini Neon con el nivel xhigh. Ambos recibieron por texto el problema, fragmentos de código y datos agregados de simulación de 56. No recibieron videos personales ni resultados del nuevo examen. Sus respuestas son recomendaciones de diseño. La implementación, los cálculos y la decisión del lector se hicieron localmente. Los archivos Fable.md y Neon.md se conservan como notas locales separadas.

## Fable 5.2

Recomendó aprender la trayectoria de una toma gemela sin foco, conservar hipótesis incompatibles y comprobar si una rama anterior podía estar tomando información del futuro. Señaló que dos relojes pueden concordar al compartir el mismo error de iluminación.

Se implementaron el objetivo por parche, la comparación entre relojes de arquitectura idéntica, un control de respuestas nulas, la banda simultánea de color y la comprobación con recortes físicos. La prueba detectó y permitió corregir una sobrescritura tardía de una emisión. Los recortes no garantizan que los fotogramas comprimidos sean idénticos si se hubiese detenido la cámara antes.

Queda pendiente un conjunto calibrado de tiempos posibles que incluya explícitamente la ausencia de cruce. Los cuantiles internos se usan como control auxiliar. No hay evidencia para presentar su dispersión como un intervalo de confianza de segundos. Si faltan mapas para la comparación, el motor conserva la cifra previa cuando ésta cumple su propio control de tiempo. La cobertura adicional requiere corroboración.

## Gemini Neon

Propuso linealizar la cámara, estimar ganancias por canal con referencias en la falange, separar el tinte de los brillos y penalizar la corrección cuando la separación es incierta. También propuso enfrentar el mismo tejido a recorridos opuestos y repetir la exposición.

Se incluyó un comparador con inversión aproximada de la compresión de luces, cuartil inferior de la falange y tinte estimado. La red principal usa hipótesis de sustracción, cambios entre parches, referencias por canal y señales de saturación. Se estudió una segunda exposición de color variable. El comparador físico por sí solo tuvo mayor error que la reconstrucción aprendida. No se identificó una respuesta física única de la cámara ni se ajustó una fuente gaussiana completa en cada visita.

## Decisión sobre los gradientes

Daniel propuso diferenciar la densidad de puntos donde cambia el color. Se abrió un protocolo separado con manos nuevas. La comparación de cortes mostró que una mayor tasa de detección puede proceder de la calibración del permiso. El visor y el clasificador auxiliar quedan disponibles. No se permite que una señal de cambio de tejido se interprete automáticamente como recuperación al 90 %.
