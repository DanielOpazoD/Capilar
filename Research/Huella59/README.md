# Capilar 59 · Reconstrucción de la huella de compresión

El laboratorio 59 estima cómo se distribuyó el blanqueamiento en 25 zonas del pulpejo y cuánto de ese patrón permanece. La cifra principal sigue siendo el **T90 óptico desde el primer movimiento de retirada** del operador. El lector elegido conserva las cifras de 58B y permite una incorporación tardía si concuerdan los dos mapas y no queda una señal incompatible con el reposo. El perfil usa los datos disponibles al realizar la visita. Una proyección del 10 % en la pantalla no confirma un T90.

[Tratado y revisión](Tratado.md) · [Reproducción](Metodo.md) · [Examen](datos/Elegido.json) · [Réplica](datos/Replica.json) · [Historia comparada](datos/Trayectoria.json) · [Fuentes](datos/Referencias.json)

## Qué cambió

| Prueba | Versión | Válidas / cruces | Error menor de 0,50 s | Error medio absoluto | Falsos |
|---|---|---:|---:|---:|---:|
| Examen, 3.200 MP4 | 58B | 449 / 1.818 | 303 | 0,511 s | 11 |
| Examen | 59 | 452 / 1.818 | 306 | 0,509 s | 11 |
| Réplica, 1.144 MP4 | Ambas | 169 / 672 | 123 | 0,413 s | 2 |
| Dos bancos, 4.344 MP4 | 58B | 618 / 2.490 | 426 | 0,484 s | 13 |
| Dos bancos | 59 | 621 / 2.490 | 429 | 0,483 s | 13 |

Los 13 falsos son los mismos videos para 58B y 59. Diez nunca llegaron al corte y tres se anunciaron antes de un cruce que sí ocurriría. La ganancia aislada de cobertura fue de 0,12 puntos porcentuales y no se reprodujo en la segunda muestra. Los tiempos comunes no cambiaron. En el examen, el conjunto de corrección y ampliación dio 302 aciertos frente a 303 con 58B. Por eso se descartó corregir el reloj anterior. La opción elegida se llama **ampliacion** en los archivos. En Resultados.json y Por-video.csv la etiqueta 59 designa la variante completa que se ensayó, no la entregada. Elegido.csv y Replica.csv identifican el lector entregado sin ambigüedad.

## En qué avanzamos

- En la prueba espacial hubo 273 secuencias utilizables de 384. Entre 61 pares laterales utilizables de 96 previstos, la red acertó el sentido en 60 y la referencia temprana en 52. Error absoluto de persistencia de 6,0 puntos porcentuales entre 205 secuencias con huella.
- Solo 5 de 267 cruces de 8 a 10 s obtuvieron cifra válida y ninguno cumplió la tolerancia. De los 2.490 cruces, se acertaron 429. Hay que mejorar el registro de la maniobra, la estimación del color final y la decisión ante pausas.
- La [sonda de cinco arquitecturas](Sonda.md) contrasta la propuesta de modelar explícitamente el tiempo y la luz. Sus resultados no habilitan ninguna medición.
- En la relectura de 50 a 59 con las mismas visitas hay 142 aciertos más y 15 falsos menos. La mayor parte del avance precede a 57. Con menos de cinco segundos entre cruce y emisión, 56 logró 306 aciertos y 59 logró 303.

## Cómo abrirlo

El paquete local contiene Tratado-Capilar-59.pdf, Explorar.html con 32 escenas de cuatro manos seleccionadas, tres ejemplos de lectura adicional y los archivos de auditoría. Para el lector extrae el ZIP completo y abre Medir-59.command en macOS con las dependencias instaladas. Perfil-59.command exporta 1.150 filas de trayectoria de investigación junto al video si hay una ventana válida. El análisis es local.

Solo simulación. La reserva 2.1.5 se mantuvo fuera del entrenamiento y de la evaluación. Los archivos del usuario, las aplicaciones de macOS e iPhone y los permisos de publicación no se modificaron. Sin validación clínica ni demostración de superioridad frente a personas.
