# Método y reproducción de Capilar 44

La medida objetivo es el T90 del pulpejo. Empieza en el primer movimiento de retirada del operador, incluso si aún tapa el tejido. En simulación termina en el primer instante en que queda el 10 % del cambio de color esperado. El lector estima ese tiempo retrospectivamente. La fecha en que se atreve a confirmarlo suele ser posterior. El cronómetro no se inicia cuando por fin aparece una región blanca.

## Qué usa el lector

1. El detector anatómico existente intenta localizar punta, huella de contacto y comienzo de retirada en prefijos desde el segundo 7 hasta el 13 del archivo. El resultado de la primera visita aceptada fija la pose y la escala. El operador puede llevar guante. Los videos contienen dos o tres dedos.
2. Una plantilla de gradientes rojos alrededor del pulpejo, los bordes y la falange estima el desplazamiento de cada muestra directamente respecto al cuadro de referencia. La correlación tiene refinamiento subpíxel y votación entre regiones. Se enmascaran posiciones sin soporte. El comparador geométrico es un piloto de flujo óptico Lucas–Kanade, distinto de los comparadores temporales 41C y 43. La transformación dinámica solo estima traslación.
3. Se releen 25 parches sobre el contacto, 25 sobre la punta, 36 testigos de falange y uno de fondo. Se calculan contrastes locales, cambios por parche y diferencias entre centro, bordes y dos zonas de la falange. El reloj usa una referencia posterior a la retirada entre 0,49 y 1,08 s. Los pesos de los testigos se reducen al apartarse de su color inicial y su aportación cromática está acotada. El reposo previo está separado y solo puede impedir una cifra.
4. Tres redes convolucionales temporales reciben 76 posiciones con 69 rasgos y una máscara. Estiman el déficit residual, la probabilidad de cruce, la forma de la recuperación y un tiempo. Cada prefijo solo deja pasar observaciones ya recibidas. Los filtros pueden leer en ambas direcciones dentro del prefijo. No es inferencia cuadro a cuadro. Otras tres redes comprueban la compatibilidad del color con el reposo. Se entrenaron 64 épocas para el reloj y 44 para la comprobación. Se usaron 1.267 trayectorias válidas de 549 manos de escuela, con 545 recuperaciones completas, 537 parciales y 185 controles.
5. La vía breve requiere una localización independiente concordante con el ancla, evidencia óptica local, una trayectoria observable antes del cruce, al menos 4,5 s observadas después de la retirada y un segundo posterior al cruce estimado, además de coherencia con los relojes anteriores. Para esta vía se admiten estimaciones mayores de 0,55 y de hasta 4,5 s. No se usa el T90 verdadero para elegir la rama. La decisión de desarrollo conservó el tiempo de la red y usó los otros relojes como comprobación. El umbral del veto direccional de color fue 0,006 en ln(G/R). Los detalles completos están en politica44.py.
6. Se mantiene la primera cifra. La ruta de lectura local recalcula el prefijo exacto antes de entregarla. Las rutas anteriores aún pueden actuar si la vía rápida carece de evidencia. En las salidas hay que distinguir entre un estado interno de recuperado sin cifra y un T90 emitido. Ambos se auditan.
7. Se calibró el semiancho de la banda usando el máximo del error dividido por la escala por mano, con la corrección de orden para muestra finita. Solo seis de las 96 manos generaron una cifra rápida válida en calibración. El nivel de referencia fue 80 % y el factor de 44 fue 3,653. Las bandas son descriptivas y condicionales a tener una medición válida. No protegen contra falsos positivos.

## Desarrollo y pruebas

Se eliminó una relación artificial entre duración de la recuperación y anchura del reflejo. Los miembros de cada familia conservan la misma iluminación, cámara, guante y trayectoria. Se evalúan recuperaciones completas, detenciones con déficit entre 11 % y 30 %, ausencia de blanqueamiento, pausas con reanudación y detenciones ya pasado el cruce. Los ensayos breves duran 18 s y los mixtos 40 s. En los mixtos, 120 de 180 recuperaciones continuas superan los 10 s. Las ventanas de 1, 3, 4,5 y 10 s son límites sobre la fecha de confirmación. No se conoce de antemano el instante del cruce.

Las semillas son disjuntas entre escuela, desarrollo, calibración, examen, réplica y tercera serie. Los casos históricos se usaron para investigar errores. Ninguna de sus cifras entra en los resultados nuevos. Se sellaron los pesos y la política antes de puntuar los exámenes. La unidad de remuestreo es la mano simulada. Se utilizaron 5.000 remuestras emparejadas con reposición e intervalos percentiles al 95 %. La comparación en tomas comunes solo incluye videos donde ambos emitieron una cifra tras un cruce real.

Fable 5.2 sugirió conservar una relocalización independiente, perturbar la pose y comparar contra una respuesta constante. Gemini Neon propuso mantener la identidad de los parches, usar contraste interno y perturbar solo la falange. Se implementaron esas pruebas. La reconstrucción dinámica de giro y escala, la factorización de la señal por parches y un modelo entrenado con video real quedan pendientes.

44B probó la continuidad con una localización intermedia y la confirmación breve repetida. En desarrollo pasó de 20 a 21 cifras y en la revisión histórica de 72 a 74. Las tres cifras adicionales tuvieron al menos 1 s de error. Se descartó antes de la prueba complementaria.

44C conserva los rasgos temporales del pulpejo, congela además las variaciones de los testigos de falange y reentrena las seis redes desde cero. Mantiene la política de 44 y recalibra el ancho de banda. Se evalúa únicamente en la tercera serie. La intervención de color altera solo los 36 testigos de las redes nuevas. Las entradas de los motores anteriores siguen intactas. Por ello, resistir esta intervención no equivale a resistir un cambio real de luz en todo el video.

## Ejecución local

Desde Research/Tejido44, en el entorno local del proyecto con Python, NumPy, PyTorch, SciPy, OpenCV y FFmpeg. Se requieren los modelos y datos locales de etapas anteriores, incluidas las carpetas build/r32, build/r41, build/r43 y build/r44. Los videos y binarios no se distribuyen con el código fuente.

```bash
export PYTHON="../../../work/env/bin/python"
export PYTHON="$(cd "$(dirname "$PYTHON")" && pwd)/python"
source ./entorno.sh
"$p" analizar44.py /ruta/a/video.mp4
"$p" analizarC44.py /ruta/a/video.mp4
./verificar.sh
./reproducir.sh
```

La verificación contrasta huellas, tablas, pruebas y vistas del panel con el material existente. La reproducción repite los exámenes y los recortes con los pesos ya fijados. Reutiliza archivos intermedios si existen. La auditoría histórica adicional se ejecuta con explorar44.py. Para un entrenamiento nuevo se necesita una carpeta de trabajo distinta con los modelos previos. Generar escuela, desarrollo y calibración con banco44.py, registro44.py y estable44.py, ejecutar formacion44.py y entrenar44.py, calcular entradas con comparar44.py, ventanas44.py y consistencia44.py y ejecutar ajustar44.py. El entrenamiento de la variante está en fija44.py y ajustarC44.py. Una ejecución nueva puede producir pesos distintos. No sobrescribir los sellos de esta evaluación.
