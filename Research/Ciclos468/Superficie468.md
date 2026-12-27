# Capilar 468 · ¿Qué parte del pulpejo recupera el color?

La mano simulada permite comprobar si seguimos el mismo tejido mientras cambia la imagen. La estimación usa la toma y su captura óptica. La geometría interna del simulador se reconstruye después para auditarla.

## Método

- En una imagen de reposo de 144 × 256 píxeles, el centro de 462 y el eje de la falange de 463 orientan una cuadrícula de 7 × 7 zonas. De ellas, 37 centros quedan dentro del radio de 18 píxeles. Cada zona representa 5 × 5 píxeles de reposo.
- Se parte de la transformación afín de 462. El flujo óptico bidireccional de textura del canal rojo, medido desde el reposo, corrige localmente cada centro. Un promedio gaussiano regulariza las diferencias entre vecinos. La corrección se atenúa si el flujo es incoherente, se aleja del registro original o desaparece la textura. Se excluyen cambios locales de área fuera de (0,5, 2) veces el área inicial.
- En cada zona se calcula el cambio logarítmico de los canales verde y azul respecto del rojo. Se descuenta la mediana de al menos dos testigos válidos entre cuatro sectores remotos de la falange. Una iluminación localizada que no alcance esos testigos aún puede confundirse con recuperación.
- A los 0,5 s se fija el componente conectado que más ocupa las nueve zonas centrales entre los que muestran blanqueamiento. Se requieren al menos tres zonas en la huella y contraste local de al menos 2 unidades logarítmicas sobre escala 100 y el 28 % de la mediana central. Se pondera por contraste inicial y calidad del seguimiento. Las zonas no se seleccionan de nuevo según el final que muestren.
- Las 19 observaciones van de 0,5 a 9,5 s desde la retirada estimada. Cada curva expresa el déficit de color relativo al que todavía se observaba a los 0,5 s. Un valor de 1 indica ese déficit inicial y 0 equivale al color de reposo corregido. La pérdida de una lectura deja un valor nulo. Falta de huella significa que este método se abstiene.

La función `superficie468.predict(path, capture=None)` devuelve `center`, compatible con 462/463, y `surface`. Esta incluye el área nominal en píxeles cuadrados, centroide, deformación, coherencia, soporte y zonas con coordenadas, peso, contraste y curvas corregida y sin corregir. El índice de coherencia penaliza la dispersión entre zonas. Estos índices son descriptivos. La huella aproxima el cambio óptico inicial y puede omitir tejido recuperado antes de los 0,5 s. El centro de 462 aprovecha el registro de la secuencia completa, por lo que el procedimiento es retrospectivo.

## Reproducción

Desde este directorio con los vídeos y capturas de 472 ya preparados y el registro histórico de 462 para 466 disponible en build. El cálculo geométrico se ejecuta localmente con OpenCV. El entrenamiento posterior es independiente de la auditoría.

```bash
source ./entorno.sh
CAP_468=3 "$P" -Bu mapas468.py cache 472 desarrollo examen replica
CAP_468=2 "$P" -Bu mapas468.py map 472 desarrollo examen replica
CAP_468=2 "$P" -Bu mapas468.py map 466 desarrollo extra examen replica
CAP_TRUTH=2 bash verdad468.sh desarrollo examen replica
"$P" -B evaluar468.py
"$P" -B -m unittest pruebas468
```

Los mapas se generan en `$Z12`. Cada archivo de registro se verifica contra el SHA-256 de su vídeo. El evaluador comprueba la igualdad del centro con el registro histórico en 648 tomas y vuelve a leer desde el vídeo la primera toma RGB de una mano por grupo para comprobar la paridad con los mapas.

## Control geométrico

Tomé una única secuencia RGB sin pérdida por mano, con recuperación programada. Volví a generar la escena, comprobé que sus píxeles coincidían con la captura y apliqué la deformación conocida de cada punto de la malla. El error se mide en píxeles de la imagen de análisis. Se promedia primero dentro de cada mano. El error de seguimiento compara el movimiento estimado con el movimiento del mismo punto de reposo. El error del centro compara la posición inicial con el centro del atlas del simulador, calculado con sus propios pesos.

| Grupo | Huella disponible | Seguimiento afín → local, todas las manos | Centro 462 → centroide 468, con huella |
|---|---:|---:|---:|
| Desarrollo | 5/8 | 0,173 → 0,148 | 1,999 → 1,422 |
| Examen | 23/24 | 0,220 → 0,188 | 2,272 → 1,299 |
| Réplica | 21/24 | 0,212 → 0,184 | 2,542 → 1,102 |
| Examen y réplica | 44/48 | 0,216 → 0,186 | 2,401 → 1,205 |

En examen y réplica el seguimiento mejoró en 47 de 48 manos. Para el centroide mejoraron 39 de 44 y empeoraron cinco. Cuatro manos carecían de registro válido en la primera muestra y quedaron fuera de esa comparación. Los intervalos percentiles del 95 % de la diferencia, con 10 000 remuestreos por mano, son de −0,036 a −0,023 píxeles en seguimiento y de −1,557 a −0,846 en el centro. En los 29 078 pares zona–instante conservados, el seguimiento pasa de 0,211 a 0,183 al promediar por mano.

Las nueve zonas centrales contienen en promedio el 28,0 % del peso óptico del simulador, la huella seleccionada el 75,7 % y el disco de 37 centros el 78,0 %. La huella retuvo en promedio 34,9 zonas. La mayor superficie explica buena parte de la diferencia con el núcleo. El peso captado por sí solo no demuestra que se excluya correctamente un dedo vecino o un reflejo.

[Resultados por grupo](Geometria468.json). Estos controles comprueban geometría en simulaciones. El T90, las abstenciones y los falsos positivos del sistema completo requieren su propia evaluación. Falta contrastar el centro con marcas de tejido en grabaciones reales.
