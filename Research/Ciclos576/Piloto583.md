# 583 · ¿Puede una segunda observación separar la luz aditiva del tejido?

**Vale la pena comprobar la estabilidad de una referencia óptica independiente en un banco de pruebas.** La secuencia simétrica con referencia separó bastante mejor dos causas bajo los supuestos del simulador. Cuando el testigo sufrió su propio cambio de iluminación, la ventaja desapareció. Ante una sombra que afecta a ambas fuentes como lo haría el tejido, todas las decisiones coincidieron.

[Programa reproducible](piloto583.py) · [Protocolo, huella del programa y recuentos](Piloto583.json) · [Piloto previo](../Ciclos570/diferencial574.py)

## Qué se pregunta

El detector intenta reconocer si una parte del contraste observado también aparece en el incremento de luz reflejada. El resultado es binario. **No mide T90, ni confirma la llegada al 90 %, ni demuestra perfusión.** No se alteró la app. Los dos estados ópticos son variables matemáticas. Se desconocen la factibilidad, la sincronización y los efectos del procesamiento de una cámara real.

Cada escenario reutiliza las mismas 8.192 familias simuladas, una observación por familia y condición. Las cuatro variantes comparten las escenas, la cinética, los errores y el número de muestras. Cada variante observa 16 instantes de la misma ventana, ocho por estado. Se comparan un solo cambio y cuatro bloques simétricos. En los bloques simétricos el estado está equilibrado a ambos lados del centro temporal, lo que anula el aporte directo de la deriva lineal al contraste entre estados. Ambos diseños usan el mismo ajuste de dos rectas locales para estimar el contraste en el centro. Las variantes con testigo dividen la señal de cada canal por la respuesta simultánea de una referencia, normalizada por la respuesta esperada en ese estado.

## Resultados de reconocimiento óptico

Cada porcentaje corresponde a un denominador de 8.192 dentro de su columna. Una mayor proporción de tejido reconocido y una menor proporción de luz aditiva aceptada indican mejor separación. La columna de sombra común muestra el límite de este método.

| Escenario | Patrón | Testigo | Tejido reconocido | Imitación aditiva aceptada | Sombra común aceptada |
|---|---|---|---:|---:|---:|
| Estable | Un cambio | Sin | 74,29 % | 2,88 % | 74,29 % |
| Estable | Un cambio | Con | 79,42 % | 1,44 % | 79,42 % |
| Estable | Simétrico | Sin | 80,82 % | 1,50 % | 80,82 % |
| Estable | Simétrico | Con | **86,62 %** | **0,21 %** | **86,62 %** |
| Adverso | Un cambio | Sin | 9,31 % | 8,79 % | 9,31 % |
| Adverso | Un cambio | Con | 48,57 % | 10,28 % | 48,57 % |
| Adverso | Simétrico | Sin | 10,94 % | 8,94 % | 10,94 % |
| Adverso | Simétrico | Con | **60,86 %** | **7,52 %** | **60,86 %** |
| Adverso con testigo contaminado | Un cambio | Con | 4,97 % | 4,71 % | 4,97 % |
| Adverso con testigo contaminado | Simétrico | Con | 4,48 % | 4,21 % | 4,48 % |

En la última condición, las dos variantes sin testigo son idénticas a las del escenario adverso. La caída de imitaciones aceptadas al 4,21 % se explica en gran parte por el rechazo generalizado. El detector acepta apenas el 4,48 % del tejido. La separación se reduce a 0,27 puntos porcentuales.

Con iluminación estable, al pasar de un cambio sin testigo a la secuencia simétrica con testigo hubo 1.010 reconocimientos de tejido adicionales y 219 falsas aceptaciones aditivas menos. En condiciones adversas se ganaron 4.223 reconocimientos y se evitaron 104 falsas aceptaciones aditivas, pero quedaron **616 imitaciones aceptadas**. Añadir solo el testigo al cambio único en esas condiciones llegó a empeorar las falsas aceptaciones aditivas de 720 a 842.

En las 2.383 familias con T90 programado de al menos 6 s, la variante simétrica con testigo reconoció el contraste en 2.330 casos estables y 1.751 adversos. **El fenómeno todavía podía estar en curso.** Una condición de contraste tisular fijo con recuperación parcial del 65 % fue aceptada en 4.586 de 8.192 casos estables por esa misma variante. El detector carece de una prueba de finalización.

## Por qué hay una ambigüedad insalvable en estas señales

La familia de recuperación cambia el color del tejido y multiplica ambas contribuciones de luz. El control aditivo produce exactamente las mismas observaciones en el estado inicial, pero el incremento ilumina una superficie cuya reflectancia no se ha modificado. Esto permite distinguirlos si el contraste del incremento es suficientemente preciso.

El segundo control aplica a las dos contribuciones el mismo factor local por una causa ajena al tejido. El testigo exterior no recibe ese cambio. El programa verifica la igualdad numérica de las señales y la igualdad de las decisiones para cada familia. Esta construcción establece un límite de identificación. No estima la frecuencia de esas imitaciones en la práctica.

## Alcance y reproducibilidad

Las condiciones adversas combinan ganancia espectral variable, cambios asociados al estado, deriva curva de la iluminación y errores de lectura y calibración. El tercer escenario añade una perturbación propia del testigo. La simulación presupone respuesta lineal en dos canales, geometría estable de la zona de interés y respuesta de referencia conocida. No incluye las transiciones reales entre estados ni errores de seguimiento anatómico.

Se conservaron los tres límites de contraste del piloto 574, incluidos el 0,011 del contraste previo, el 0,008 del incremento y el 42 % de desacuerdo máximo relativo. El script registró semilla, reglas, patrones y huella del programa antes del primer cálculo. Dos ejecuciones consecutivas coincidieron. La réplica local se hace con `python3 -B piloto583.py` desde esta carpeta con NumPy instalado. El programa comprueba el registro antes de simular y compara los resultados con el archivo guardado. Los intervalos del JSON son diferencias porcentuales emparejadas con aproximación normal al 95 % en el simulador.

Antes de proponer cambios en el teléfono, convendría comprobar sobre una superficie inerte si el testigo conserva una referencia fiable ante movimientos, cambios de ganancia y sombras privadas del testigo. Si eso falla, esta fuente no debería autorizar por sí sola ninguna cifra.
