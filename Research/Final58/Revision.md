# Revisión técnica de la ronda 58

Astra dirigió el desarrollo, entrenó los modelos y realizó los ensayos locales. Se solicitaron dos revisiones independientes de fragmentos de código y resultados agregados de simulación. Las respuestas no constituyen validación externa. No se enviaron videos personales ni material clínico.

* **Gemini Neon** recibió la consulta mediante gemini-4-neon-xhigh con esfuerzo xhigh. Propuso retirar el plano espacial y el cambio asociado al rojo antes de proyectar la huella, estudiar la diferencia centro–borde y desordenar las coordenadas conservando las trayectorias. Se incorporaron estas comparaciones. La permutación casi no cambió la discriminación del final. La supresión de un plano por sí sola resultó débil.
* **Fable 5.2** recibió la consulta mediante claude-fable-5-2 con esfuerzo max. Su respuesta llegó después de fijar las reglas. Sugirió medir llegadas locales persistentes, ajustar una superficie con dos coordenadas y un término radial, localizar el centro de energía y controlar si bastaba con el movimiento y el muestreo. Las comprobaciones posteriores se documentan en [el estudio de gradientes](Gradientes.md). La prueba de cambio de escala verifica el cálculo de llegadas en una onda analítica. No demuestra invariancia del lector completo ante otra cámara o velocidad.

## Prueba de atajos

Se entrenaron dos bosques de árboles con 12.078 observaciones tardías de 1.715 manos de 55 a 57. Solo recibieron las seis variables por muestra de tiempo, distancia al corte, movimiento, apoyo, dispersión y distancia a la imagen disponible más próxima. El seguimiento que las origina depende del video. No se les entregó el color ni las etiquetas de diseño como entrada.

| Serie | Mapas | AUC de cruce | Error medio sin color | Mediana fija histórica |
|---|---:|---:|---:|---:|
| Examen | 2.572 | 0,495 | 1,852 s | 1,829 s |
| Réplica | 1.097 | 0,520 | 1,818 s | 1,807 s |

En estas visitas el control no mejoró el error de predecir siempre la mediana histórica. Esto reduce la sospecha de que el registro por sí solo resuelva la tarea. No excluye atajos ligados a los colores sintéticos, la visibilidad del pulpejo, la selección de visitas o la interacción entre entradas.

## Decisiones que se mantienen

El reloj mide T90. El color de reposo se usa para comprobar compatibilidad y nunca sustituye la meseta al estimar segundos. No se impuso una dirección única de propagación, un tiempo de observación proporcional al T90 ni una cifra ante una detención dudosa. El visor identifica los valores conocidos del simulador. Se conserva la abstención. No se puede deducir superioridad frente a humanos ni rendimiento en pacientes a partir de estas series.
