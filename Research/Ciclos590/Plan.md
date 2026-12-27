# Capilar 590–594 · Plan antes del examen

**Pregunta**. Con la captura pasiva Directa 570 ya existente en la compilación 574, ¿mejora el reconocimiento de una recuperación completa sin confundirla con un cambio local de luz? El comparador es 582, último lector pasivo con las mismas señales. 588B requiere dos iluminadores y ocho subexposiciones por paso. No corresponde usarlo como comparador directo en el teléfono.

| Etapa | Intervención | Comprobación |
|---|---|---|
| 590 | Simular radiancia difusa y especular sobre un elipsoide y retirar idealmente el reflejo | Mantener el mismo ruido, la sombra y el movimiento |
| 591 | Estudiar RGB central, espectro relativo con testigos, geometría con aprendizaje auxiliar y acceso al canal virtual | Cuatro semillas por variante, mismo presupuesto. Las tres primeras funcionan con la cámara habitual |
| 592 | Reconstruir contrastes de los tres canales y estimar el efecto del giro en una superficie curva | Fijar una referencia por toma antes de comprimir, verificar con seis instantes reservados de reposo. Comprobar acuerdo temporal y espectral después |
| 593 | Combinar el reloj físico y los neuronales y estimar cuándo confiar | Congelar las reglas con desarrollo y calibración antes de ver resultados de examen. Comparar una política de expansión y una limitada a revisar las cifras de 582 |
| 594 | Transferir a otro simulador y al código Swift que extrae los datos de la cámara | Mantener en el denominador los fallos de captura, las sombras y las copias idénticas. Lector local de exportaciones 570 |

El tiempo cero lo aporta la anotación del primer movimiento de retirada. La prueba no mide el error al localizarlo. T90 es el primer cruce del 90 % del cambio programado, hasta 8 s. Se observan hasta dos segundos adicionales para confirmarlo. La abstención no declara prolongación. No se alterará el resultado del iPhone sin validación de transferencia a datos reales. Nada de la reserva 2.1.5 ni datos privados se utiliza aquí.

## Particiones y decisión

Las semillas y hashes de entrenamiento están en nube/matrices.json. Se separan familias completas. Entrenamiento y selección suman 24.576 y 2.560 secuencias. Desarrollo y calibración contienen 400 familias cada uno. Examen principal de 640 familias habituales, 640 con perturbaciones más fuertes, 400 de otro simulador y 360 secuencias sintéticas de 32 perfiles procesados en Swift. La réplica adicional de 640 familias queda separada para verificar una corrección o repetir el resultado inicial. Las matrices se pueden preparar y calcular antes del cierre, sin consultar rendimientos.

Se consideran por separado la cobertura de cifras, la proporción de todas las llegadas con error absoluto estrictamente menor que 0,5 s, el error absoluto medio de cifras y el error en tomas medidas en común. Desglosar 6–8 y 7,5–8 s. Los controles no tienen cruce y las pendientes cruzan después de 8 s. Un solo falso positivo o anticipación nuevos respecto de 582 por identidad de toma en cualquier examen impide promover esa regla, aun si el total mejora. Los pares idénticos exponen un límite del sensor. Comparar por banco y remuestrear familias completas para las diferencias de aciertos. Ninguna simulación establece eficacia clínica.
