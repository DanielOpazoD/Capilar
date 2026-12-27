# Protocolo propuesto para evaluar Capilar en personas

**Borrador para revisión · sin reclutamiento ni pruebas prospectivas ejecutadas**

## Objetivos y referencias

El objetivo técnico es comprobar si el programa localiza el pulpejo comprimido y estima de manera reproducible el intervalo entre el primer movimiento de retirada y el 90 % del cambio de color observable. El objetivo de concordancia humana es comparar ese intervalo con el retorno de color percibido por observadores ciegos. Son dos criterios de fin distintos. Presentarlos por separado.

El [estudio de observadores y análisis automático de 2026](https://link.springer.com/article/10.1186/s40635-026-01001-4) ofrece un antecedente para el enmascaramiento y la variabilidad entre lectores. El presente protocolo exige presión directa de un dedo sobre la cara palmar y no presupone equivalencia entre métodos.

## Diseño y registro previo

- Estudio prospectivo pareado. Obtener revisión ética y consentimiento aplicables antes de grabar. Limitar el campo al dedo y su entorno. Usar identificadores de estudio, eliminar audio y metadatos innecesarios, cifrar el archivo y definir custodia, acceso y plazo de eliminación. Mantener los originales fuera de Git.
- Incluir diversidad de tonos de piel, dispositivos, operadores e iluminación. Registrar frecuencia y tiempos reales de presentación, resolución, códec, rango dinámico, movimiento, color del guante, número y ubicación de los dedos visibles, reflejos y disponibilidad de reposo inicial. Registrar la compresión y la temperatura si se conocen. No inferir fuerza a partir del vídeo.
- Tres repeticiones por persona, con orden de condiciones balanceado. Distribuir entre participantes las combinaciones de guante, ausencia de guante, dedo aislado y varios dedos. Conservar el inicio de retirada y un tramo posterior de color estable. Incluir controles sin compresión efectiva, cambio de luz, otro dedo, uña y reflejos. Mantener las maniobras ambiguas en un grupo explícito.
- Separar un piloto para dimensionar la muestra según el ancho deseado de los límites de acuerdo y del intervalo del porcentaje de falsos positivos, teniendo en cuenta agrupamiento y abstenciones. Fijar tamaño, exclusiones, márgenes de aceptación, precisión por subgrupo y plan de análisis antes de abrir la serie final. Reservar participantes, operadores y teléfonos completos. Congelar modelos, código, parámetros y lista de vídeos mediante huellas.
- No usar estos resultados experimentales para dirigir atención clínica. Cualquier evaluación de utilidad diagnóstica exigiría un estudio y desenlaces específicos.

## Lectura independiente

Al menos dos personas revisan los vídeos en orden aleatorio sin estimación automática, curvas, tiempo del otro lector ni datos de desenlace. Repiten una fracción predefinida tras un intervalo de lavado. Conservan todas las marcas originales antes de la adjudicación por un tercero.

1. Marcar la superficie objetivo, el dedo que presiona y el primer desplazamiento sostenido hacia afuera. Anotar también el último cuadro inmóvil. Mantener el intervalo entre ambos como incertidumbre de inicio.
2. Marcar el primer cuadro sin oclusión, la zona de palidez máxima y el retorno visual sostenido. Permitir «no evaluable» con motivo. Distinguir final prematuro y ausencia de pulpejo visible.
3. Un equipo independiente define regiones sobre el tejido observado y una referencia óptica externa con método preespecificado, idealmente captura calibrada y sincronizada. Si no se dispone de ella, limitar la conclusión al acuerdo entre observadores. Un sensor de contacto, si existe, aporta otra marca temporal y no reemplaza el primer movimiento.
4. En una fracción pareada, comparar la toma completa con cortes prefijados sin mostrar al lector las otras versiones en la misma sesión. Las variantes conservan el identificador del participante y la maniobra.

## Análisis

- Informar el flujo completo desde vídeos recibidos a evaluables, tiempos emitidos, abstenciones por causa y conflictos de localización. Para el seguimiento usar máscara o centro manual, distancia normalizada y solapamiento con el operador. Separar control negativo con tiempo, lectura en el dedo incorrecto y tiempo erróneo en el dedo correcto.
- Para toda maniobra válida, informar cobertura y proporción dentro del margen predefinido contando las abstenciones en el denominador. En las parejas medibles calcular sesgo, MAE, percentiles y Bland–Altman para medidas repetidas. Inspeccionar sesgo proporcional y heterocedasticidad. Remuestrear por participante conservando juntas repeticiones y variantes.
- Para concordancia entre lectores usar ICC de acuerdo absoluto, modelo de dos vías y medida individual, con intervalo del 95 %. Presentar también el acuerdo intraobservador y el de cada lector con el algoritmo. No tratar la media de lectores como verdad fisiológica.
- Presentar tablas de concordancia en 2 y 3 s como análisis exploratorio, con categoría separada para abstención. Los cortes son puntos de comparación. No se establece con ellos una indicación clínica.
- Desglosar por duración, tiempo cubierto, final incompleto, teléfono, operador, tono de piel, número de dedos, iluminación y guante. Informar denominadores e incertidumbre. Comparar métodos sobre las mismas maniobras. Los fallos en la reserva final pasan al siguiente ciclo de desarrollo y requieren otra serie para confirmación.
