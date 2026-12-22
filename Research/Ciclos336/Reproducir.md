# Repetición de 336–340

## Resultados portátiles

El informe HTML abre sin red. Desde la carpeta de resultados, Python 3.12 con NumPy permite recalcular las puntuaciones, la comparación adicional y el panel. Los dos CSV de óptica contienen solo simulaciones. El resultado de la calibración de una toma real se distribuye como parámetros redondeados y errores agregados. No se incluye la grabación, su traza ni series reales.

```bash
python3 -B pruebas340.py
python3 -B diagnostico340.py
python3 -B panel340.py
```

| Archivo | Uso |
|---|---|
| [Tomas340.csv](Tomas340.csv) | 850 registros, verdades, huellas de bytes, decisiones por modelo, ruta Swift. Los tiempos internos están en segundos. El campo screen manda sobre la presencia de un intervalo interno. |
| [Gemelos338.csv](Gemelos338.csv) | 400 pares. Primer cuadro distinto y primer final de ocho cuadros persistentes. opticalT y opticalStop usan la aproximación de 320 puntos. |
| [Optica338.csv](Optica338.csv) | Auditoría con todos los píxeles de cada mano, familia e intensidad antes de las variaciones de cámara. idealFull alimenta el informe. |
| [Ablacion340.csv](Ablacion340.csv) | Contraste posterior de Hill sin rampa de color. Cada clave se refiere al original con rampa. La huella SHA pertenece a la nueva variante. |
| [Alarmas340.csv](Alarmas340.csv) | Auditoría individual de las alarmas del banco principal y del instante en que los gemelos se vuelven diferentes. |
| [Resultados340.json](Resultados340.json) | Cobertura, precisión, remuestreo, penalizaciones, errores de lado y alarmas de ambos sistemas. |
| [Diagnostico340.json](Diagnostico340.json) | Recuentos pareados con y sin rampa. |
| [Paridad339.json](Paridad339.json) | Mayor diferencia por archivo entre ruta individual y por lotes. |
| [Patron336.json](Patron336.json) | Error agregado de reproducción del cambio de la zona testigo. |
| [ModeloColorSintetico340.json](ModeloColorSintetico340.json) | Resultados del lector de la serie temporal procedentes solo del ensayo sintético de 40 s en Mac. |

En las mediciones de investigación, una celda vacía indica dato ausente. Para 334 y 334R el lado −1 indica <8 s, +1 indica ≥8 s y 0 indica incertidumbre. El comparador fijo de 8 s se puntúa al final del archivo. Las otras tomas se puntúan según la emisión histórica, aunque la política de investigación sea retrospectiva. Se cuentan los dos tipos de falsa alarma por separado, sin cruce y antes del cruce. El MAE utiliza todas las estimaciones válidas, incluidas las de lado incierto. La media por tramos equivale al porcentaje total por familia porque los denominadores son idénticos. Los intervalos de las diferencias son percentiles empíricos del remuestreo estratificado de manos. Un rango de cero a cero expresa ausencia de cambios en estas parejas, sin garantía para otras manos.

## Reconstrucción desde el repositorio completo

Se utilizó el entorno local heredado de Capilar con macOS Apple Silicon, Xcode, FFmpeg con libx264 y libx264rgb, Python 3.12, OpenCV, PyTorch, NumPy y SciPy. Los pesos anteriores y los sellos de la réplica deben estar presentes. El archivo portátil contiene esta campaña, pero no los pesos anteriores. La cadena de 334R comprueba los archivos históricos y Sello339.json congela el perfil y el adaptador. El árbol de trabajo temporal se ubica en build/ciclos336. Para repetir desde cero usa un árbol independiente limpio con las dependencias de investigación instaladas. No combines cachés de distintos generadores. Los hashes de video pueden cambiar con otras versiones de FFmpeg.

Desde Research/Ciclos336 en la copia completa se ejecutan estos pasos. Los dos primeros scripts de Python con entradas privadas son opcionales y solo reproducen el ajuste original si se dispone de esa toma y su traza autorizada. Se verifican orientación y tiempos de presentación. La traza requiere frame, tiempo_s, x, y, ref_x, ref_y y diametro_px sobre la imagen vertical reducida a 180 × 320, con centros normalizados. Se usan archivos de salida nuevos.

```bash
source ./entorno.sh
"$P" -Bu calibrar336.py "$MOV" "$TRAZA" "$CARPETA_PRIVADA/ajuste.json"
"$P" -Bu patron336.py "$MOV" "$TRAZA" "$CARPETA_PRIVADA/patron.json"
```

Para repetir la evaluación basta con el perfil congelado.

```bash
source ./entorno.sh
bash escena.sh simulador338.py
bash escena.sh huella338.py
bash escena.sh optica338.py
cp "$B/Optica338.csv" .
bash perfiles339.sh
"$P" -Bu base339.py --banco
"$P" -Bu paridad339.py
bash swift340.sh
"$P" -Bu exportar340.py
"$P" -Bu pruebas340.py
bash escena.sh ablacion340.py crear
"$P" -Bu ablacion340.py leer
cp "$B/Ablacion340.csv" .
"$P" -Bu diagnostico340.py
"$P" -Bu panel340.py
```

Para una sola toma autorizada, desde esa misma carpeta, usar `"$P" -Bu base339.py --video "$MOV"`. La pantalla de investigación se limita a ≥8 s. La prueba requiere la cadena de modelos de investigación del repositorio.

Para repetir la comprobación del exportador opcional, desde la raíz del repositorio, elegir un directorio temporal nuevo. El comando de dispositivo compila sin firma ni instalación.

```bash
temp="$(mktemp -d)"
bash iPhone/directa328.sh
CAPILAR_340_SINTETICO="$temp/ventanas.json" bash iPhone/directa328.sh --completa --deformar
build/r63/verificar/.venv/bin/python -B Research/Ciclos336/ventanas340.py "$temp/ventanas.json"
bash iPhone/probar.sh dispositivo
```

## Alcance de las comprobaciones

Las tomas de Hill sin rampa se generaron después del análisis principal. Se reprodujo cada una de las 100 versiones con rampa, verificando byte a byte las huellas del RGB de entrada, del flujo enviado al codificador y de la película original. Los 100 archivos de intervención sin rampa usan la ruta de lectura individual. No entran en el recuento de 850 ni se utilizan para elegir umbrales. La comparación histórica de movimiento y perfil ya estaba predefinida. No se usó la reserva 2.1.5.

El CSV de decisiones omite datos personales. Los resúmenes de exportación reales requieren tratamiento privado incluso si no contienen imágenes. La prueba Swift de escritorio enlaza PhoneAnalysis y las fuentes compartidas en un ejecutable de Mac. Se reproduce el criterio de presentación para texto de estado, cifra e intervalo. No se ejecutó la interfaz del iPhone físico.
