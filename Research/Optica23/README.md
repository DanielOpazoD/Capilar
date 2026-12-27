# Capilar 23 · Luz, tejido y cámara

15 de diciembre de 2026. Investigación sintética local. El T90 de la aplicación sigue siendo el cruce observado del 90 % del cambio de color del pulpejo, desde el primer movimiento de retirada. El nuevo lector estima otro objetivo experimental, el tiempo de recuperación de la fracción de sangre simulada. Los resultados de este banco no se pueden trasladar a pacientes ni comparar directamente con las cifras de la app o las de otras rondas.

## Qué cambia en el simulador

- [Geometría](fisica.py). Intersección de rayos de una cámara en perspectiva con una punta elipsoidal y un cuerpo de sección elíptica. Coordenadas en mm, normales, profundidad y visibilidad por píxel. El mapa de blanqueamiento y los pliegues están ligados a la superficie. La orientación cambia entre videos. Hay un segundo dedo opcional y un operador móvil con guante azul o piel y uña dorsal. La sombra se aproxima desde la silueta del operador.
- [Óptica](fisica.py). Trece bandas entre 440 y 680 nm. El modelo combina atenuación epidérmica por melanina y dérmica por mezcla de hemoglobinas, un recorrido efectivo dependiente de la dispersión y los ángulos, iluminación difusa y reflejo aditivo. Los espectros proceden de [Scott Prahl, hemoglobina](https://omlc.org/spectra/hemoglobin/summary.html) y [Steven Jacques, melanosomas cutáneos](https://omlc.org/spectra/melanin/mua.html). Se usaron 150 g/L y 64 500 g/mol en la conversión a absorción, y la ley cutánea 1,70 × 10¹² λ⁻³·⁴⁸ con λ en nm. La [revisión de Jacques](https://doi.org/10.1088/0031-9155/58/11/R37) orienta la distinción entre absorción y dispersión. Los demás parámetros son supuestos de simulación. El render interpola la integral de color con un polinomio cúbico por rayo.
- [Cámara](escena.py). Sensibilidad RGB genérica, exposición y balance de blancos con adaptación de primer orden, desenfoque, ruido dependiente de señal, recorte, respuesta sRGB, cuantización a 8 bits y compresión. El foco especular secundario decae al soltar. La variación de iluminante se puede activar por separado.
- [Lector](lector.py). Reutiliza la localización, el comienzo de retirada y el seguimiento de Curva22. Solo recibe el video. Excluye los primeros 0,16 s del ajuste para reducir la oclusión manteniendo el origen del reloj. Invierte sRGB sobre promedios locales, resta en logaritmos el cambio de un testigo en la misma falange y comprueba el contraste de nueve zonas. Exige cuatro zonas utilizables y revisa el contraste rojo y azul. Ajusta el cambio de verde a una exponencial estirada con amplitud, forma y desplazamiento libres. Los descartes por cola o ajuste son filtros experimentales. No hay un intervalo de incertidumbre individual validado.

Las ópticas y el sensor no están calibrados contra un iPhone. No se simulan la deformación mecánica del tejido, la uña del paciente, los cambios de postura durante la recuperación, la propagación espacial del flujo ni un procesamiento HDR real. Las falanges son rígidas, la escena es vertical y el fondo es sencillo. El tiempo de perfusión de todas las zonas es compartido. Los parámetros de pigmento son escenarios ópticos, sin equivalencia poblacional demostrada.

## Cuánto separa la óptica dos definiciones de T90

[Experimento en un punto ideal](capas.py) en las condiciones base, giro y pigmentación de 96 escenas. Se conoce el centro exacto, la asíntota y el instante de retirada. Se elimina el ruido y se mide el cruce del 90 % en cada representación. El signo del sesgo es estimación menos tiempo programado.

| Representación | Sesgo medio | Error absoluto medio | Máximo absoluto |
|---|---:|---:|---:|
| Fracción de sangre | 0,000 s | 0,000 s | 0,000 s |
| Verde lineal | −0,699 s | 0,699 s | 2,104 s |
| Verde codificado sRGB | −0,379 s | 0,379 s | 1,146 s |
| Verde sRGB con el inicio oculto durante 0,25 s | +0,010 s | 0,213 s | 0,541 s |
| Logaritmo del verde lineal | −0,149 s | 0,149 s | 0,582 s |

El inicio oculto puede compensar un adelanto óptico en promedio y mantener errores individuales grandes. Estas diferencias dependen de las hipótesis del modelo. No deben sumarse como constantes a las lecturas reales. [Datos de las capas](capas.json).

## Iteración y prueba independiente

En el piloto de 108 maniobras y 36 controles, la primera versión con verde/rojo acertó 26 veces, el ajuste verde con testigo central acertó 49 y una referencia basada en el cuartil inferior de nueve parches acertó 54. Esta última generó 14 falsas lecturas en los 18 controles combinados y se descartó. La elegida se abstuvo en los 36 controles y en 18 adicionales de reflejo aislado. Hubo cambios simultáneos de filtros y ajuste durante el piloto. El factorial posterior aísla mejor la elección de canales.

Se fijaron [protocolo](Plan.md), [huellas](congelado.sha256) y lector en el commit 8e4c1e3 antes de evaluar la prueba. Sin ajuste con la reserva 2.1.5. El banco independiente contiene 96 escenas, cada una con siete maniobras y tres controles. Hay seis tiempos, cuatro formas de curva (incluida una mezcla de dos exponenciales), dos opciones de guante y dos de vecino. Cada video dura 18 s, con retirada a los 3 s y muestreo a 24 o 30 fps. Los métodos desconocen esos valores y las etiquetas. La verdad del simulador se une al resultado usando identificadores opacos y verificando SHA-256.

| Medida | Cruce verde corregido de Curva22 | Ajuste de densidad óptica |
|---|---:|---:|
| Cifras entre 672 maniobras | 524 (78,0 %) | 501 (74,6 %) |
| Aciertos con error < 0,5 s entre 672 | 241 (35,9 %) | 341 (50,7 %) |
| Aciertos entre las cifras emitidas | 46,0 % | 68,1 % |
| Error absoluto medio de cifras disponibles | 0,942 s | 0,515 s |
| Percentil 90 del error absoluto | 2,217 s | 1,148 s |
| Error absoluto medio en las 481 con ambas cifras | 0,917 s | 0,470 s |
| Cifras en 288 controles sin recuperación | 9 (3,1 %) | 5 (1,7 %) |

El aumento fue de 14,88 puntos porcentuales en aciertos sobre el total. El intervalo descriptivo del 95 % por remuestreo de las 96 escenas fue de +10,56 a +19,20 puntos. Las variantes están emparejadas. El intervalo describe este simulador. El grupo de comparación es un cruce de investigación previo a los filtros de la aplicación.

| T90 programado | Videos | Aciertos anteriores | Aciertos nuevos | Cifras nuevas | Error absoluto medio nuevo |
|---|---:|---:|---:|---:|---:|
| 0,9 s | 112 | 42 | 41 | 58 | 0,579 s |
| 1,8 s | 112 | 34 | 69 | 85 | 0,300 s |
| 3,0 s | 112 | 37 | 61 | 89 | 0,424 s |
| 4,0 s | 112 | 45 | 63 | 87 | 0,430 s |
| 5,5 s | 112 | 46 | 57 | 92 | 0,662 s |
| 7,5 s | 112 | 37 | 50 | 90 | 0,698 s |

La localización quedó a un radio o menos del centro programado en 902 de 960 videos. Los 341 aciertos nuevos cumplieron también ese criterio. El error medio absoluto de inicio fue de 0,038 s entre 956 localizaciones disponibles. En las maniobras sin cifra nueva, 142 fallaron por contraste, 24 por ajuste, tres por espectro y dos por localización.

**Regresiones.** Entre 96 controles por condición, la falsa lectura pasó de 1 a 0 con cámara automática, de 8 a 1 con varios efectos y de 0 a 4 con reflejo aislado. Las cuatro últimas ocurrieron con pigmento simulado bajo. El brillo puede producir un cambio cromático con la dirección y duración que acepta el ajuste. En las maniobras con todos los efectos simultáneos los aciertos bajaron de 8 a 6 entre 96. La respuesta con dos exponenciales fue difícil, con error medio de 0,816 s entre las cifras nuevas. No se activa el lector en Swift. La próxima prueba debería variar el recorrido y la rugosidad del reflejo y comprobar si se puede distinguir una franja especular del mapa localizado del pulpejo.

## Prueba de compresión pedida en la revisión con Fable

[Factorial](factorial.py) de 32 escenas adicionales, 24 con señal y ocho sin señal. Se cruzaron el reflejo, el control automático de la cámara y la codificación, para 256 videos. Se enviaron los mismos bytes de cada fotograma a RGB sin pérdida y H.264 4:2:0 con pérdida. Cada fila compara los ajustes disponibles en ambos formatos y ambos canales antes del filtro final.

| Reflejo | Automática | Pares | RGB verde | RGB verde/rojo | 4:2:0 verde | 4:2:0 verde/rojo |
|---|---|---:|---:|---:|---:|---:|
| No | No | 24 | 0,252 s | 0,215 s | 0,355 s | 0,564 s |
| No | Sí | 20 | 0,292 s | 0,372 s | 0,424 s | 0,738 s |
| Sí | No | 8 | 0,782 s | 0,660 s | 0,738 s | 1,204 s |
| Sí | Sí | 5 | 0,669 s | 0,787 s | 0,416 s | 0,866 s |

El cambio de formato incluye conversión de color, submuestreo y cuantización. No permite atribuir el efecto a un paso específico. En este banco adicional el lector elegido acertó en 80 de 192 maniobras y entregó cero cifras en 64 controles. Las últimas dos filas tienen pocos pares. [Resultados completos](resultados.json).

## Reproducir desde esta carpeta

Python 3.12, NumPy 2.5.5, SciPy 1.18.1, OpenCV 5.1.0, FFmpeg 9.1 con libx264 y libx264rgb, y Node para comprobar el visor. Usa un directorio de salida nuevo. Los archivos de video quedan fuera de Git. Las versiones de códec pueden cambiar los bytes.

```sh
set -e
dest="$(mktemp -d)"
shasum -a 256 -c congelado.sha256
python -m unittest
python banco.py "$dest" prueba
python factorial.py "$dest"
for lote in prueba factorial
do
  python lector.py "$dest/$lote/clips" "$dest/$lote/lectura.jsonl"
done
python puntuar23.py "$dest" "$dest/revision.json"
cmp resultados.json "$dest/revision.json"
python comprobar.py "$dest/prueba"
python capas.py
python laboratorio.py "$dest/visor" "$dest/vistas.json"
node test_visor.js "$dest/visor/Laboratorio.html"
```

El visor funciona sin conexión. El video de ejemplo muestra a la izquierda la cámara fija y a la derecha la cámara automática con luz y brillo variables. Se pueden regenerar las 144 tomas iniciales con `python banco.py "$dest" piloto`. Las variantes descartadas del piloto no forman parte del lector congelado.
