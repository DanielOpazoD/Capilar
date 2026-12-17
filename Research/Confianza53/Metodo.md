# Método y reproducción de Capilar 53

## Probar el lector

En la entrega local, abre **Explorar.html** en un navegador con MP4. Funciona sin conexión. Elige una escena y cambia entre los cortes del gráfico. El botón de reproducción mueve el fotograma por el tramo seleccionado. Los relojes y la decisión corresponden al corte completo. El trazo verde es un contraste cromático relativo, el naranja es la referencia del canal rojo y la línea vertical azul indica el cruce programado por el simulador. El centro del pulpejo es una estimación. Las escenas se seleccionaron para estudiar comportamientos y errores.

En macOS, **Medir-53.command** abre un selector de archivos y también acepta una ruta. Usa solo material autorizado. El lector local de investigación devuelve el T90 óptico, el tiempo al que tomó la decisión y los motivos de espera. Si se abstiene, la duración queda sin determinar. El archivo puede durar hasta 40 s. Las observaciones se limitan a los primeros 10 s desde la retirada estimada. La cifra requiere que se reproduzca la decisión sobre recortes sin recodificar. Algunos códecs, contenedores, cambios de orientación y marcas temporales pueden impedir que se reproduzca.

El ejemplo sintético de la entrega incluye una pausa. Se estima la retirada en el segundo 4,50 del video. El programa pide más imágenes a los 8,50 s desde esa retirada y comunica el resultado a los 9,21 s. La estimación de T90 es 4,42 s. El simulador programó 4,57 s.

El paquete contiene los motores y pesos de inferencia. Requiere Python con sus bibliotecas y FFmpeg con ffprobe en el PATH. El entorno y los bancos completos no forman parte del paquete. El archivo requisitos.txt recoge las versiones de las bibliotecas principales en el Mac de prueba. La versión de PyTorch debe estar instalada o disponible en la ruta de importación del entorno. Se probó con Python 3.12, NumPy, SciPy, PyTorch, scikit-learn y OpenCV. Con el entorno activo, desde la raíz del ZIP extraído se puede ejecutar lo siguiente.

```sh
shasum -a 256 -c archivos.sha256
PYTHON="$(command -v python3)" zsh outputs/Capilar-53/Medir-53.command outputs/Capilar-53/Ejemplo-simulado.mp4
```

## Cómo se aprende a elegir

- **Tarea**. El objetivo es el tiempo desde que comienza la retirada hasta el 90 % de la recuperación óptica programada en el pulpejo comprimido. La respuesta se emite solo después de obtener evidencia suficiente. Se distingue entre el tiempo medido, la demora para confirmarlo y el coste de procesar el archivo.
- **Mismo tejido**. Se conserva el desplazamiento del centro óptico en coordenadas del dedo. En cada visita se registran las imágenes contra la referencia de la primera lectura. Se vuelven a medir 49 ubicaciones del disco y las referencias de la falange. Se compara la variación cromática en cuatro sectores con cambios acromáticos y ruido. La ganancia en un sector exige que ambos contrastes de canal aumenten. Se preservan aparte las respuestas heredadas sin mapa.
- **Relojes**. Se añaden dos ajustes de forma con amplitud y asíntota libres y tres redes convolucionales temporales que en conjunto dan un reloj de fase. Este localiza el cruce en 46 posiciones visibles. Recibe supervisión auxiliar sobre la forma, las pausas y la parte de la curva posterior al cruce. Los expertos pueden compartir errores. El método exacto y las condiciones de cada ruta están en [Decision.md](Decision.md).
- **Confianza**. Un bosque estima por reloj el error absoluto acotado en el entrenamiento y el acierto suavizado alrededor de medio segundo. Otro estima la distribución del error con signo relativo al reloj de referencia. Las preferencias por proximidad al centro de esa distribución se ponderan considerando también los errores mayores de medio segundo. La mezcla final depende de las señales de reanudación. Se conserva el corte fijo del 90 %. El apoyo del reposo puede vetar o aplazar y se excluye del cálculo de segundos. El voto de confianza es una puntuación de desarrollo. La dispersión heredada de los relojes no equivale a un intervalo de confianza calibrado.
- **Espera**. Los objetivos de entrenamiento se calculan sobre predicciones fuera de muestra dejando fuera manos completas. Se estima si la próxima oportunidad mejoraría una utilidad que premia acertar a menos de medio segundo, resta error y penaliza responder antes del cruce. También se predice el posible rescate de un error inicial. La política combina lo aprendido con reglas explícitas. Se comprueba si hay cuadros nuevos en una fracción distribuida de la imagen. Este requisito excluye copias con cambios locales pequeños. Es posible que el movimiento global, una iluminación cambiante o una recompresión lo superen.

## Separación de datos y sellos

| Uso | Manos | Videos | Observaciones |
|---|---:|---:|---:|
| Red de fase, material histórico del curso 52 | 2.334 | 12.402 | 8.085 |
| Confianza y espera, desarrollo y pruebas antiguas ya conocidas | 658 | 5.334 | 4.475 |
| Piloto de desarrollo 53 | 64 | 768 | 540 |
| Examen principal | 240 | 2.880 | Un desenlace por video |
| Transferencia de pausas y lentos | 120 | 480 | Un desenlace por video |
| Reanudación al límite | 64 | 256 | Un desenlace por video |
| Prueba de mesetas cercanas | 480 | 2.400 | Un desenlace por video |
| Réplica técnica de la corrección | 36 | 432 | Un desenlace por video |

Los conjuntos se separaron por mano. Las visitas y los dedos de una mano permanecen en el mismo pliegue. Para la espera hubo 2.146 transiciones entre visitas. El material histórico incluye exámenes conocidos y algunos componentes heredados ya habían visto parte de ese material. La referencia para generalización son las manos nuevas. Todos los bancos usan variantes del mismo simulador. Sin videos personales, reserva 2.1.5 ni ajuste con la reserva 48C.

El plan inicial se registró en 8d8f20a. Se corrigió la indexación del molde del límite antes de generar ese banco y se añadió la prueba de mesetas en 2f62b0e. El código de estimación, reglas y pesos se congelaron en 9bae026 antes de abrir los exámenes. El control físico descubrió dos violaciones de estabilidad. Se conservan el análisis original, sus fallos y sus dos cifras en [Original.json](datos/Original.json). La corrección 0b88ca7 aplica la primera decisión en orden cronológico sin tocar los parámetros. Se verificaron de nuevo las tres tomas afectadas por el orden de los lectores. El resultado corregido reutiliza los mismos exámenes y es posterior a esa inspección. La réplica c01169d usa manos nuevas con la retirada colocada cerca del comienzo de segundo.

## Reproducir en el repositorio completo

Se necesitan todos los motores previos, los pesos y las cachés de entrenamiento de rondas anteriores si se desea reentrenar. Los exámenes usan los pesos sellados. Para regenerar videos, partir de una carpeta de trabajo nueva con dichos pesos en build/r53. Los bancos originales conservan el sello de su generador en el momento de crearlos. Si los bancos ya están disponibles se omite su generación. Ejecutar desde Research/Confianza53.

```sh
source ./entorno.sh
"$PYTHON" banco53.py
"$PYTHON" observar53.py examen transferencia limite desafio
"$PYTHON" inspeccion53.py examen transferencia limite desafio
"$PYTHON" corregir53.py
"$PYTHON" gemelos53.py
"$PYTHON" placebo53.py
"$PYTHON" replica53.py
"$PYTHON" colision53.py
"$PYTHON" resumen53.py
"$PYTHON" calidad53.py
"$PYTHON" sitio53.py
"$PYTHON" coste53.py
"$PYTHON" panel53.py
NODE_PATH="$(cd ../../build/r46/check/node_modules && pwd)" node panel53.cjs
```

El examinador estricto examen53.py detiene el proceso al detectar cambios físicos. Para reproducir el análisis original se usa inspeccion53.py, que preserva cada excepción de estabilidad junto al resultado sin corregir. corregir53.py vuelve a validar todas las situaciones con dos instantes en conflicto y exige que las demás hayan pasado. controles53.py permite hacer los mismos placebos de placebo53.py en paralelo con el examen. Las pruebas del navegador usan Chrome y playwright-core.

Para un nuevo entrenamiento en una copia de desarrollo, generar antes historia y piloto con observar53.py. Ejecutar entrenar53.py, fase53.py, explorar53.py, testigo53.py, después las funciones ready de explorar53.py para historia y piloto y finalmente consejo53.py. Los pesos resultantes requieren su propio sello y nuevos exámenes. El código de la prueba anterior debe conservarse sin cambios.

## Archivos de auditoría

En la carpeta de entrega, **Mediciones.csv** separa la referencia, el cambio de reloj, la decisión de espera y la ampliación. **Decisiones.csv** muestra cada visita, pesos y relojes, incluso candidatos que podrían quedar fuera del tiempo visible y que por sí solos no se publican. **Errores.csv** recoge todas las cifras de 53 que fallaron el criterio de acierto. **Subgrupos.csv** separa duración, cámara, movimiento, guantes, dedos y reflejos. **Relojes.csv** compara los diez candidatos sobre los mismos casos con mapa y al mismo instante, acotados al tiempo disponible. Su mejor opción a posteriori utiliza el valor real y solo sirve como cota exploratoria. **Placebos.csv** registra las repeticiones de cada espera.

## Colaboración

Astra dirigió la implementación y evaluación. Se consultó a Claude Fable 5.2 con esfuerzo máximo y a Gemini Neon con xhigh sobre fragmentos de código y resultados simulados de 52. Sus revisiones se incluyen en Fable.md y Neon.md. Se incorporaron la comparación de expertos, las visitas intermedias, la comprobación por sectores y los desafíos de congelación y mesetas. Se eligió una política híbrida que conserva el lector anterior como referencia. El tamaño y el diseño de estas simulaciones no garantizan un riesgo universal de cero falsos.
