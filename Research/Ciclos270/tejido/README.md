# Capilar 272–273 · Volver al punto original

El ajuste estima la proyección de un centro y seis puntos periféricos. Parte de un eje y un centro conocidos. Verifica bandas de textura que no participaron en el ajuste fino. Tras una pérdida exige dos proyecciones plausibles próximas entre sí. En la combinación se da prioridad al registro 267 cuando tiene una lectura y se consulta el curvo en el resto.

Cada serie usa 24 manos nuevas, cuatro condiciones por mano y 121 cuadros por condición, a 12 Hz. El error admisible es el 5 % del diámetro de referencia. Cada mano aporta muchos cuadros correlacionados.

| Serie | 267 | Plano | Curvo | Combinación | Visibles |
|---|---:|---:|---:|---:|---:|
| Giro 3D | 3.055 | 808 | 4.494 | 5.368 | 9.432 |
| Deformación | 5.207 | 5.194 | 6.800 | 7.977 | 9.432 |

No hubo enlaces durante los 2.184 cuadros ocultos o sustituidos de cada serie, ni errores de centro mayores del 5 % entre los aceptados. El rastreador 267 perdió definitivamente el registro en las 96 reapariciones. El plano recuperó 14/48 y 40/48. El curvo recuperó 48/48 en ambas series con medianas de 0,67 y 0,25 s hasta la primera posición correcta. En giro, solo 22/48 regresaron en el primer cuarto de segundo.

En los cuadros aceptados por ambas geometrías (808 y 5.194), el error medio periférico bajó del 0,284 % al 0,081 % del diámetro con giro y del 0,378 % al 0,090 % con deformación. El centro en deformación empeoró levemente del 0,072 % al 0,077 %. El simulador curvo y la reconstrucción comparten hipótesis geométricas. La serie de deformación usa otro generador. La inicialización asistida y la textura sintética facilitan la tarea.

En 18 clips dorsales el seguimiento anterior aceptó 919 de 1.080 cuadros, el plano 942 y el curvo 960. Las 960 posiciones curvas aceptadas mantuvieron coherencia dentro de 2,7 px al sumar una traslación entera conocida. Un video aportó solo un cuadro aceptado. Se desconoce el error anatómico real y el T90. La prueba en una toma privada corta aceptó 8 de 36 cuadros con ambos modelos geométricos. Esa toma queda fuera del paquete.

Los experimentos de T90 siguen usando el registro previo mientras se evalúa la transferencia. Para auditar los conteos ejecutar `python tejido/verificar.py` con NumPy. Se incluyen [Resultados.json](Resultados.json) y [Registros.npz](Registros.npz).
