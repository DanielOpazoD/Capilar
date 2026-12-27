# Diagnóstico local de la entrada

`diagnostico.py` inspecciona un archivo vertical del usuario sin modificarlo. No escribe vídeos, miniaturas, mapas ni resultados. Imprime por consola un registro JSON por toma sin el nombre del archivo. La lectura se realiza en CPU con la cadena local de Capilar, sus pesos 67 y el entorno científico del proyecto. Cerrar la terminal en lugar de publicar su salida si el vídeo es privado.

Desde `Research/Ciclos84` se carga el entorno del proyecto.

```sh
. ./entorno.sh
P=../../build/r63/verificar/.venv/bin/python
"$P" -B entrada/diagnostico.py ../Invariancia82/Caso1-1.mp4
"$P" -B entrada/pruebas.py -v
"$P" -B entrada/recortes82.py
"$P" -B entrada/confirmar82.py --procesos 4
```

## Qué distingue

1. `lector` conserva la explicación del segmentador de `reposo69.py`. Si pasa, usa el seguimiento original para distinguir reposo oculto, falta de oclusión, pérdida de tejido, discordancia y disponibilidad de perfil. Si se observan dos cambios, pero faltan cuatro pasos de respaldo tras el segundo, el diagnóstico lo identifica aparte. Las palabras «entrada» y «presión» de este bloque describen las suposiciones del lector.
2. `ventanas` separa la duración total observada entre las marcas de tiempo decodificadas de lo disponible desde el movimiento candidato. El requisito de 9,90 s después de la retirada pertenece al lector actual. Sin candidato no se calcula un intervalo restante. La comprobación de duración no identifica el dedo ni confirma contacto.
3. `reposo` resume la visibilidad al comienzo. Se conservan por separado el movimiento y la fracción de muestras con visibilidad estimada superior a 0,55 desde medio segundo después del inicio del cambio candidato. Una confianza visual baja puede indicar oclusión, seguimiento fallido o imágenes distintas de las simulaciones usadas para el entrenamiento.
4. `candidatosMovimientoS` compara el detector anterior de `inicio78.py` con tres criterios. Los tiempos están referidos a la primera imagen del archivo. No son una duración de relleno. `null` representa una abstención, incluyendo la presencia de varios episodios compatibles.

## Búsqueda sin etiquetas

La función `diagnose(t,x)` recibe solo marcas de tiempo y fotogramas BGR de 48 × 80. Busca hasta doce máximos locales de cambio de los mosaicos, quitando el salto medio de exposición. Retrocede desde cada pico para localizar el primer cambio sostenido. La búsqueda recorre la grabación retrospectivamente. Las marcas de movimiento no miden la latencia de un lector en vivo.

- **Flujo.** Se estima desplazamiento local respecto de la mediana del campo óptico. Se descartan vectores sin correspondencia de ida y vuelta, en particular al revelarse una superficie. Se necesitan al menos dos pasos coherentes. La dirección hacia el borde se estima respecto del centro de la imagen y puede fallar con encuadres excéntricos. Este criterio no segmenta anatómicamente dos dedos.
- **Visibilidad.** Tres redes de seguimiento congeladas de Capilar 67 procesan tres desfases temporales a 4 Hz. Se contrasta la visibilidad de 13 zonas antes del movimiento con la posterior al pico. Se exige que dos redes crucen el nivel 0,55 con una diferencia mayor de 0,25. Las tres redes comparten familia de datos de entrenamiento. Los votos no son ensayos independientes.
- **Conjunto.** Se requiere una única apertura con aumento de visibilidad y movimiento local contrastado, sin dirección predominante hacia el centro. `conjunto` señala el comienzo del cambio de imagen. `primerPasoConjunto` señala la primera correspondencia de flujo fiable dentro del episodio. Una discordancia temporal entre ambas es motivo para revisar las imágenes.

Este módulo nunca completa la referencia ausente ni rellena fotogramas. Tampoco cambia una abstención del lector. Un reflejo, una mano que entra, movimiento de cámara o la desaparición de una oclusión ajena al procedimiento pueden producir indicios ambiguos. Identificar movimiento no demuestra recuperación del mismo tejido.

## Ensayo de recortes

`recortes82.py` usa únicamente las doce películas sintéticas del panel público 82 y sus cinco ejemplos seleccionados. Construye ocho ventanas por película en memoria, sin recodificación. El recorte usa la referencia temporal publicada para delimitar la ventana y puntuar el resultado, pero el detector no recibe dicha referencia, identificadores, guante ni metadatos. Los controles negativos son la entrada sin salida, una ventana desde +1 s y otra desde +5 s. Los clips y recortes de una misma mano son dependientes. Los controles cuantifican falsas propuestas de movimiento, un desenlace diferente de una cifra falsa de relleno.

La comparación es exploratoria. Los umbrales de búsqueda se fijaron antes de puntuar los recortes de 82. El desarrollo incluyó la inspección local de un ejemplo real sin referencia, por lo que no cabe considerarlo validación externa. Las diferencias de error absoluto se calculan solo entre los candidatos de cada método y siempre deben leerse junto a la cobertura sobre el total.

### Piloto con ejemplos publicados

Cada fila contiene las mismas 12 películas de cinco manos, cuatro con guante. Las primeras cinco filas muestran cuántas localizaron la retirada simulada con error absoluto menor que 100 ms. Las últimas tres indican cuántas generaron un candidato de movimiento sin retirada. En esas tres filas conviene que el recuento sea bajo.

| Ventana | Movimiento 78 | Hacia el borde | Cambio de visibilidad | Conjunto |
|---|---:|---:|---:|---:|
| Completa | 10 | 8 | 12 | 12 |
| Inicio hasta +0,45 s | 10 | 8 | 12 | 12 |
| Inicio hasta +1,5 s | 10 | 8 | 12 | 12 |
| −1,4 a +2,2 s | 12 | 8 | 12 | 12 |
| −0,7 a +0,9 s | 12 | 8 | 12 | 12 |
| Solo entrada, hasta −0,15 s | 12 | 0 | 0 | 0 |
| Desde +1 s durante 3,6 s | 0 | 0 | 0 | 0 |
| Desde +5 s durante 3,6 s | 0 | 0 | 0 | 0 |

En los vídeos de 3,6 s que incluyen la salida, el segmentador histórico devolvió «sin retirada» en 9 y «observación corta» en 3. El método conjunto y la visibilidad sola acertaron igual en este piloto. El primer paso óptico fiable coincidió con el fotograma de referencia en los 12 vídeos del ejemplo. Ese resultado requiere réplica.

### Segunda muestra de la ronda 82

`confirmar82.py` requiere los MP4 históricos de `build/r82/prueba/clips`, `build/r82/testigo/clips` y sus respectivos índices JSON. Verifica las huellas de los archivos del piloto y de cada película. Elige un clip por cada una de las 60 manos de cada brazo, ordenando por semilla ascendente y rotando las posiciones 0 a 9. Procesa los 120 clips en tres ventanas y excluye del resumen las cuatro manos en común con el piloto. Las 116 manos restantes contribuyen una vez a cada fila. Las ventanas de una misma mano están relacionadas.

Los brazos y las variantes del simulador son conocidos de la investigación histórica. La nueva comprobación separa las manos del piloto y congela el algoritmo de movimiento, pero no transforma esos datos en una cohorte externa. Cada referencia marca el inicio del desplazamiento programado, sin implicar que el tejido continúe visible ni que se complete una recuperación. Los intervalos descriptivos de Wilson se calculan por ventana sobre las 116 manos. La comparación pareada cuenta ganancias y pérdidas de detecciones dentro de 100 ms o de abstenciones correctas en el control.

Las 116 manos incluyen 56 del brazo prueba y 60 del testigo. Hay 61 con guante y 55 sin él, 57 en la cámara de examen y 59 en la de réplica. Cada posición del simulador aporta 11 o 12 manos. Se mantuvo sin cambios el código de búsqueda del piloto, identificado por las huellas que comprueba `confirmar82.py`.

| Método | Aciertos a <100 ms en 3,6 s | Aciertos a <100 ms con entrada y +0,45 s | Propuestas en solo entrada |
|---|---:|---:|---:|
| Movimiento 78 | 116/116 | 70/116 | 116/116 |
| Movimiento hacia el borde | 94/116 | 87/116 | 0/116 |
| Cambio de visibilidad | 116/116 | 113/116 | 0/116 |
| Conjunto | 116/116 | 112/116 | 0/116 |
| Primer paso de flujo del conjunto | 111/116 | 112/116 | 0/116 |

**Con 3,6 s de grabación**, las 116 propuestas conjuntas quedaron a menos de 100 ms del movimiento programado (IC 95 % del 96,8 % al 100 %). El error absoluto medio fue de 13,5 ms frente a 14,9 ms con movimiento 78, una diferencia menor que un fotograma de 30 Hz. El segmentador original indicó «sin retirada» en 101 vídeos y «observación corta» en 15. Verificar movimiento y disponer de una ventana para calcular el relleno son problemas distintos.

**Con entrada y 0,45 s después de comenzar la salida**, el método conjunto acertó en 112/116 (96,6 %, IC 95 % del 91,5 % al 98,7 %) y se abstuvo en cuatro. Obtuvo 44 aciertos adicionales y perdió dos respecto al movimiento 78. El error absoluto medio del conjunto fue de 15,2 ms entre las 112 propuestas. En este escenario, tomar el cambio de imagen dominante sin revisar su dirección o la visibilidad puede confundir la entrada con la retirada. El detector 78 tenía un sesgo de −1,83 s con 116 propuestas. El segmentador original indicó «sin retirada» en 105 y «observación corta» en 11.

| Subgrupo con entrada y +0,45 s | Movimiento 78 | Conjunto |
|---|---:|---:|
| Con guante | 33/61 | 58/61 |
| Sin guante | 37/55 | 54/55 |
| Prueba | 35/56 | 54/56 |
| Testigo | 35/60 | 58/60 |
| Cámara de examen | 36/57 | 55/57 |
| Cámara de réplica | 34/59 | 57/59 |

**Solo entrada** contiene movimiento genuino del operador, pero la ventana termina antes de que salga. El detector 78, diseñado para proponer movimiento, lo señaló en todos los controles. Si se interpretara cualquier propuesta como retirada, se cometerían 116 errores. El conjunto y la visibilidad no propusieron candidatos en esos controles (0/116, IC 95 % del 0 % al 3,2 %). En ningún caso se calculó el tiempo de relleno.

**Decisión de investigación.** La mejora respecto a buscar el cambio dominante provino del contraste de visibilidad antes y después del movimiento. Exigir además flujo local perdió una detección y no añadió rechazos correctos frente a la visibilidad sola. Usar la dirección radial aislada dejó fuera más manos. Conviene conservar el flujo como evidencia de revisión y contrastarlo en futuras grabaciones con movimiento de cámara, oclusiones ajenas a la maniobra y anotación independiente. Esta prueba no demuestra mejor precisión clínica, seguimiento continuado del mismo pulpejo ni seguridad para acortar la grabación del lector.
