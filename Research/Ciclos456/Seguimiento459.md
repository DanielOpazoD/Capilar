# Capilar 459 · ¿Seguimos la misma zona del pulpejo?

Separamos dos problemas. Un registro puede conservar con precisión el punto donde empezó y aun así estar en el lugar equivocado. Por eso contrastamos la trayectoria de un punto de reposo y, aparte, la distancia al centro de la compresión programada.

## Lector de una toma

`rastreo459.predict(path, capture=None)` usa el tiempo de retirada y el primer centro de la extracción óptica 342. Acepta la captura ya calculada para evitar repetirla. Pasa de la cuadrícula de 48 × 80 a 144 × 256 manteniendo el centro de cada píxel, mediante la transformación de 71. Promedia el rojo de los primeros 0,35 s como reposo y busca 19 instantes desde 0,5 hasta 9,5 s tras la retirada, separados por 0,5 s. Requiere esa ventana completa. Un vídeo corto, sin lectura o sin suficiente correspondencia deja `score` sin valor.

Para cada instante vuelve al fotograma de reposo. Así evita acumular errores si un borde o una oclusión temporal arrastran los puntos a otro lugar. Usa 13 zonas interiores y 42 anclajes auxiliares sobre una cuadrícula local. No todos los anclajes representan piel. El seguimiento Lucas–Kanade piramidal de ida y vuelta resalta la textura en rojo. Un ajuste afín robusto permite deformación adicional en las zonas bien determinadas. Descuenta el desplazamiento aditivo común de intensidad según los anclajes y rechaza zonas con errores altos o sin apoyo geométrico. No localiza de forma independiente el dedo presionado ni demuestra que un cambio de rojo sea ajeno a la perfusión.

| Salida | Interpretación |
|---|---|
| `support` | Fracción de las 247 observaciones aceptadas. |
| `motion` | Percentil 90 del desplazamiento del centro registrado desde el reposo, en píxeles. |
| `drift` | Percentil 90 de la diferencia con la trayectoria de 67, en píxeles. Ninguna trayectoria actúa como verdad para la otra. |
| `score` | Media de la confianza local, con ceros en las zonas descartadas y penalización por desacuerdo de distancia *d* mediante 1/(1 + (*d*/5)²). Es un índice interno sin calibración probabilística. |
| `reason` | Estado de la lectura. |

Para calcular los percentiles se requieren al menos cuatro instantes con siete o más zonas válidas. El índice utiliza todos los instantes e incluye la pérdida de apoyo. La trayectoria de 67 posterior a la retirada interviene en esta comparación, sin orientar el registro local.

## Verificación con geometría conocida

Se reprodujeron los 16 vídeos RGB con recuperación de desarrollo de 454, uno por mano simulada. `verdad459.py` verifica las huellas SHA-256 de las secuencias originales, las entregadas al codificador y su coincidencia con RGB decodificado. Invierte el campo de deformación del generador y aplica los movimientos de tejido, cámara y encuadre. El máximo residuo numérico de la inversión fue de 0,0021 píxeles en la resolución nativa. La geometría del simulador se usa solo para evaluar.

El comparador 67 traslada los mismos 13 puntos según su centro. El segundo comparador aplica la corrección de relieve 71 a esa propuesta. Se igualaron instantes, puntos y fotogramas, por lo que el segundo comparador mide el componente de registro de 71 y no todo su lector. Los errores son distancias euclidianas en la imagen de 144 × 256. Las zonas y los instantes de una mano están correlacionados.

| Objetivo y muestra común | 67 | Corrección 71 | Registro 459 |
|---|---:|---:|---:|
| Mismo punto de partida, error medio en 3.886 de 3.952 zonas | 5,16 px | 4,45 px | 0,19 px |
| Mismo punto de partida, percentil 90 | 15,13 px | 15,13 px | 0,45 px |
| Centro real de la compresión, error medio en 301 de 304 instantes | 3,75 px | 3,68 px | 3,19 px |
| Centro real, mediana | 2,10 px | 1,94 px | 2,56 px |
| Centro real, percentil 90 | 13,79 px | 13,79 px | 6,01 px |
| Centro real, errores mayores de 2 px | 162 | 135 | 223 |

El registro estabiliza el punto de partida. Sin embargo, respecto al centro de la compresión, empeora la mediana y aumenta la frecuencia de errores moderados. En la mano 31016015 el punto de partida se movió solo 0,07 px en promedio. El centro de 67 se apartó 18,58 px de su trayectoria real y el de 459 se apartó 0,17 px. En la mano 31016002 el centro inicial ya estaba 9,57 px fuera del objetivo. Mantener esa zona produjo un error medio de 9,51 px frente a 1,95 px con 67. Es una razón para conservar la señal de desacuerdo y comprobar el origen por separado.

## Una hipótesis para el siguiente ciclo

Después de estudiar esos fallos se probó una combinación exploratoria. Para cada instante con al menos siete zonas útiles se estima una transformación afín desde los puntos de reposo. Se proyecta el centro de 67 al reposo por la transformación inversa y se toma la mediana de los desplazamientos en cada eje. Al vector mediano *u* se le aplica el mismo factor 1/(1 + (‖*u*‖/5)²) para acotar cuánto puede corregir el origen. Se transporta ese único origen corregido durante toda la toma.

En los mismos 301 instantes el error medio al centro de compresión fue de 2,30 px, la mediana de 1,76 px y el percentil 90 de 4,20 px. Hubo 132 errores por encima de 2 px. La función `consensus459` de `evaluar459.py` solo interviene en este análisis posterior de desarrollo. No modifica el lector ni los mapas de 460. Habría que verificarla en manos nuevas, cámaras distintas, ausencia de compresión y oclusiones antes de estudiar su efecto sobre el T90.

## Prueba de oclusión

En cada reposo se aplicaron 20 transformaciones nuevas con traslación, rotación, escalado, cizallamiento y cambios de intensidad. Cada transformación se ensayó libre, con un disco opaco y con uno al 40 % de opacidad. Se clasificó la posición por el centro de la zona, aunque el parche utilizado puede cubrir parte del disco.

| Condición | Zonas visibles admitidas | Error medio en esas zonas | Centros cubiertos admitidos |
|---|---:|---:|---:|
| Libre | 4.147/4.160 | 0,31 px | — |
| Opaca | 662/1.982 | 0,49 px | 46/2.178 |
| Translúcida | 1.173/2.031 | 0,43 px | 227/2.129 |

Las oclusiones cuestan apoyo incluso en zonas vecinas visibles. Quedan puntos cubiertos admitidos, sobre todo con máscaras translúcidas. Esta prueba geométrica no representa guantes reales ni estima falsos positivos del T90.

## Reproducción

Desde `Research/Ciclos456`, con el banco de desarrollo 454 y las capturas de 460 ya generadas. El primer paso prepara la verdad espacial, el segundo guarda `Resultados459.json` y el tercero incluye la paridad entre una toma directa y su mapa. Sin `--paridad` las pruebas usan solo imágenes generadas en memoria.

```sh
. ./entorno.sh
bash verdad459.sh
"$P" -Bu evaluar459.py
"$P" -Bu pruebas459.py --paridad
"$P" -Bu mapa459.py desarrollo examen replica
```

Los mapas ciegos se escriben en `build/ciclos456/rastreo460{grupo}.json`. Las claves sirven exclusivamente para localizar archivos. El lector recibe imágenes y la captura óptica de esa toma. En 31016015 se comprobó la igualdad de píxeles regenerados y decodificados y la paridad de los indicadores directos y en caché con tolerancia de 10⁻⁵. Los resultados geométricos proceden de desarrollo simulado. Queda por comprobar el método en vídeo real con anotación independiente de la compresión y de referencias anatómicas.
