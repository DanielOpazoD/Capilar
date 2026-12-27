# 118 · Comprobar la identidad del tejido y avisar al grabar

La [guía de captura](../captura/README.md) está integrada en el código del iPhone. No mide perfusión. Usa la imagen de vista previa para aconsejar al operador antes de fijar la cámara. Se probaron la lógica en Swift, tres clips simulados y el efecto del encuadre sobre una demostración pública. Falta el ensayo de captura con dispositivo físico. El [registro](../captura/Resultados.json) no contiene videos personales.

## Cambiar el color sin mover el pulpejo

Tras detectar una discrepancia en la extracción se repitió el rastreo de los 192 MP4 de deriva, agrupados en 96 parejas con la misma trayectoria y dos versiones de color por escena. Es una auditoría exploratoria. Los 96 pares usan el mismo muestreo temporal en ambas versiones. Hasta la primera imagen decodificada diferente a 48 × 80, la máxima diferencia en la puntuación de visibilidad fue cero.

* En 93 pares se obtuvieron ambos perfiles. Se comparó la distancia entre las coordenadas estimadas en cada instante desde 0,75 s hasta 9,75 s. La mediana del desplazamiento máximo del centro fue 0,173 píxeles de la imagen reducida. El percentil 90 fue 0,359 y el máximo 0,917. Al considerar las trece zonas, el máximo fue 1,064 píxeles.
* En dos pares faltaban ambos perfiles. En una detención, mano 5300040, el original perdió el tejido y el gemelo con cambio de color lo conservó. Las primeras 35 observaciones de visibilidad son idénticas. La diferencia aparece en la imagen reducida a 5,633 s. El original supera el criterio de visibilidad en 32 de 37 momentos y el gemelo en 35. Se exigen al menos 34. La pérdida de reconocimiento en el original abarca de 5,75 a 6,75 s.

El desplazamiento entre gemelos mide sensibilidad al color. Un desplazamiento de cero también puede ocurrir si ambos siguen la misma región equivocada. Falta comparar las coordenadas contra la localización conocida del tejido en cada cuadro. No se infiere que el 98 % o más de las zonas sean correctas.

[Programa](../trayectoria.py) · [Visibilidad y posiciones relativas](Trayectoria.json) · [Crítica recibida de Gemini Neon](Neon.md)

## Qué corregimos al interpretar la revisión

La revisión propone un patrón óptico repetible y control continuo de exposición. La prueba pareada muestra que la perturbación recuperó el perfil perdido en el original. La guía del iPhone no participó en ese ensayo. Los 107 avisos sin desplazamiento de medio segundo en el ensayo del 115 no son falsos positivos de T90. El aviso de rojo alto señala un posible problema de captura. La discrepancia entre promedios de tejido y píxeles de cámara impide trasladar directamente el umbral.
