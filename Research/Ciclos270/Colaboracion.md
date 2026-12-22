# Revisión de las hipótesis

La [consulta](Consulta.md) describió el problema en términos de resultados agregados del simulador y solicitó propuestas de falsación. No contenía vídeo, datos identificables ni credenciales. Los dos clientes respondieron. Sus propuestas se usaron como revisión metodológica. El código, la selección del candidato y la decisión de mantener 244 quedaron a cargo de la dirección de esta ronda.

* **Claude.** Se solicitó `claude-opus-5-6` con esfuerzo máximo. El registro de uso devolvió ese identificador. El cliente también imprimió `unrecognized_model`, por lo que no se puede certificar la versión efectiva. Se adoptó su sugerencia de contrastar dos explicaciones de una misma trayectoria, modelar la covarianza y separar recuperación de identidad de actualización de plantilla.
* **Gemini.** Se pidió `gemini-4-neon-xhigh` con esfuerzo extra alto. Se adoptaron la perturbación compartida, la verificación durante los 1,5 s finales y las pruebas de la proyección ante deformación. El resultado se atribuye al cliente consultado, sin verificación independiente del servidor que lo procesó.

La coincidencia entre revisores tampoco es una validación del modelo. El criterio se fijó antes del ensayo. Se mantuvo una única regla de admisión con el reloj y los pesos congelados. Las representaciones geométricas y la comparación de cámara siguen en vías independientes hasta poder medir su efecto sobre un T90 de referencia.
