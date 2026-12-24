# ¿Se siguió la piel que estaba bajo la punta del operador?

[Visor de seis escenas sintéticas](Contacto474.html) · [Auditoría histórica](Contacto474.json) · [Localizador](contacto474.py)

## Qué se estima

El módulo recibe el archivo, la hora estimada del inicio de la retirada y el centro retrospectivo del método 462 en el pulpejo en reposo. Reconstruye en una cuadrícula de 144 × 256 la silueta que desaparece durante la retirada, sin consultar el centro para elegir el objeto móvil. Combina cambios de color entre tres observaciones previas y tres posteriores con la intensidad del movimiento en ocho observaciones intermedias, corrige por la variabilidad previa y selecciona la mayor componente conexa. Su eje principal, la desaparición temprana y la distancia al borde del encuadre aproximan el extremo distal del operador. El centro estimado de ese extremo se denomina punta.

El registro de textura roja de 459 transporta el centro del pulpejo a tres instantes entre 0,4 y 0,6 s. Se requieren al menos dos registros. El índice geométrico combina superposición de la silueta con el centro seguido, proximidad a la punta y calidad del registro. **No mide presión física ni certifica contacto.** Una mano que pasa por delante del pulpejo puede producir oclusión. La mayor componente también puede deberse a la cámara o al movimiento de otro dedo. La distancia incluye deriva de la mano entre las imágenes anteriores y posteriores. El índice no está calibrado como probabilidad.

La señal inicial de blanqueamiento se calcula aparte, con el cambio logarítmico de verde y azul relativo al rojo en nueve zonas centrales y los testigos proximales de 463. El valor es una diferencia de contraste en unidades de logaritmo natural multiplicado por 100. Ni la máscara ni el índice de contacto determinan por sí solos si se cruzará el 90 %.

## Prueba retrospectiva sobre el banco 472

Se usaron 88 manos históricas. Las tres codificaciones por mano y condición comparten la misma escena. Se comprobó el SHA de cada archivo. El índice pudo estimarse en 697 de 792 archivos. En los otros 95 falló la correspondencia inicial tras la retirada.

| Condición | Archivos | Geometría favorable | Señal inicial >4 | Ambas |
|---|---:|---:|---:|---:|
| Llega al 90 % | 264 | 158 | 217 | 158 |
| Se detiene antes del 90 % | 264 | 158 | 217 | 158 |
| Sin blanqueamiento del objetivo | 264 | 200 | 2 | 0 |

Para esta auditoría descriptiva, geometría favorable significa índice ≥0,4 y distancia ≤20 píxeles. Estos umbrales se exploraron tras examinar el banco histórico. No constituyen una medida prospectiva del rendimiento del lector final. Los conteos idénticos en llegadas y detenciones reflejan que ambos tipos comparten el blanqueamiento temprano. Exigir confirmación geométrica a todos descartaría 106 de 264 llegadas.

La geometría conocida de 48 manos simuladas permite comparar la distancia al objetivo en reposo. Para 44 de las 48 recuperaciones RGB se consiguió estimar la punta. La mediana de distancia entre la punta y el centro programado en reposo fue de 9,42 px entre esas 44, frente a 2,25 px de mediana para el centro de tejido en las 48. Las dos posiciones representan objetos distintos. El objetivo de la punta es detectar discordancias grandes, no sustituir directamente el centro del pulpejo.

En el control RGB 31028052 la mano con guante se extiende sobre los dos dedos y el izquierdo cambia de color por diseño. El centro elegido estaba a 46,94 px del objetivo simulado. La superposición fue completa y la señal inicial de 18,28, aunque el dedo objetivo no se aclaró. La distancia estimada a la punta fue de 33,60 px. El visor permite comparar esta toma con la recuperación y la detención de la misma mano. El tiempo indicado en el visor es la salida histórica de 472. Se incluyen dos manos elegidas para ilustrar el mecanismo.

## Reproducción local

Requiere los videos en caché de 472 y 478, los archivos de fotos, los mapas de superficie 478 y las trayectorias históricas de verdad468. El origen de la observación se lee de la captura del propio video y se redondea a float32, como en la preparación de los perfiles temporales. El visor lleva las imágenes incorporadas y funciona sin conexión.

```bash
source ./entorno.sh
"$P" -B lote474.py 472 examen replica extra confirmacion
"$P" -B lote474.py 478 desarrollo examen replica
"$P" -B auditarContacto474.py
"$P" -B pruebasContacto474.py
"$P" -B visorContacto474.py
node pruebasVisorContacto474.cjs
```
