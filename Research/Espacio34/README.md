# Capilar 34 · El pulpejo en el espacio y en el tiempo

Laboratorio local. El T90 comienza en el primer movimiento de retirada del operador y termina al recuperar el 90 % del cambio del mismo pulpejo. El color anterior a la presión solo sirve para comprobar las lecturas que se intentan recuperar. La etiqueta del simulador representa el déficit local de tejido, antes de la iluminación, la oclusión y la cámara.

**Se mantiene como experimento.** La mejora frente a 33 es clara en la prueba nueva. La sensibilidad a finales lentos próximos y la transferencia a los escenarios de 31 siguen por debajo de lo exigido en el [plan previo](Plan.md). No se cambió el motor de iPhone ni el de Mac. No se usaron videos personales, pacientes ni la reserva 2.1.5. El estudio carece de referencia clínica y de comparación con observadores humanos.

## Examen principal

[Resultados completos](datos/principal.json). Hay 192 familias de maniobras y 168 familias adicionales de controles adversos. Por cada mano del primer grupo se generaron seis recuperaciones con T90 conocido, cuatro controles y dos repeticiones con otro ruido. Las 384 repeticiones se reservaron para estabilidad. El examen contiene 2.976 MP4. La referencia es el lector 33 con su rescate activado. Se define acierto como error absoluto estrictamente inferior a 0,50 s. Un falso positivo es cualquier cifra en un control sin recuperación del pulpejo objetivo. Un tiempo incorrecto en una recuperación real del simulador cuenta como error.

| Lector | Cifras / 1.152 | Cobertura | Aciertos | Entre cifras | Sobre todas | Error medio absoluto | P95 del error | Falsos positivos |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 32B | 757 | 65,7 % | 276 | 36,5 % | 24,0 % | 1,23 s | 3,86 s | 0/1.440 |
| 33 | 788 | 68,4 % | 279 | 35,4 % | 24,2 % | 1,24 s | 3,65 s | 0/1.440 |
| 34 en las mismas lecturas | 788 | 68,4 % | 346 | 43,9 % | 30,0 % | 0,92 s | 2,79 s | 0/1.440 |
| 34 con recuperaciones | 835 | 72,5 % | 362 | 43,4 % | 31,4 % | 0,93 s | 2,79 s | 0/1.440 |

Se ganaron 133 aciertos y se perdieron 50. De los 83 netos, 67 corresponden a cambios de tiempo en los mismos videos y 16 a 47 cifras adicionales. En estas 47, el error medio fue 1,15 s. En total, 473 cifras erraron por al menos medio segundo y 317 maniobras quedaron sin medir. El error absoluto medio se calcula solo entre las cifras emitidas.

En 5.000 remuestreos pareados por familia, los intervalos del 95 % para 34 frente a 33 fueron de +2,34 a +6,08 puntos de cobertura, +4,60 a +9,81 puntos de aciertos sobre todas las maniobras y −0,40 a −0,21 s de error medio. Ningún control dio cifra entre los 360 de cada tipo (sin recuperación, destello, vecino activo, combinación). Cero alarmas en 360 familias deja un límite superior unilateral del 95 % de 0,83 % para la probabilidad de al menos una alarma por familia bajo muestreo independiente de estas escenas.

El intervalo de 34 se calibró con una maniobra designada por familia admitida en 69 familias de calibración. Contuvo la referencia en 747/835 lecturas (89,5 %) y tuvo un semiancho mediano de 1,61 s. El intervalo es ancho, depende del simulador y no se aplica a los relojes alternativos.

| Escenario | Maniobras | Cifras 33 → 34 | Aciertos 33 → 34 | Error medio 33 → 34 |
|---|---:|---:|---:|---:|
| Menos de 3 s | 287 | 204 → 210 | 94 → 131 | 1,15 → 0,57 s |
| 3 a menos de 6 s | 288 | 209 → 216 | 73 → 91 | 1,53 → 1,07 s |
| 6 a menos de 8 s | 194 | 131 → 142 | 30 → 42 | 1,20 → 1,03 s |
| Desde 8 s | 383 | 244 → 267 | 82 → 98 | 1,07 → 1,05 s |
| Operador con guante | 600 | 431 → 459 | 159 → 203 | 1,20 → 0,95 s |
| Sin guante | 552 | 357 → 376 | 120 → 159 | 1,28 → 0,91 s |
| Tres dedos | 384 | 209 → 229 | 76 → 91 | 1,37 → 1,09 s |
| Dos dedos | 768 | 579 → 606 | 203 → 271 | 1,19 → 0,87 s |
| Reflejo móvil | 828 | 548 → 588 | 146 → 210 | 1,48 → 1,07 s |
| Vecino activo | 614 | 399 → 423 | 133 → 183 | 1,34 → 0,99 s |

Las condiciones se solapan. Los estratos de duración se refieren al tiempo de recuperación. Los tres dedos corresponden al número de dedos de la mano simulada, aparte del operador.

## Qué aprendió la red

Se consultó a Claude Fable 5.2 con esfuerzo máximo y a Gemini 4 Neon con XHigh. Recibieron una pregunta y extractos técnicos sobre datos sintéticos, sin acceso al equipo. Ambos cuestionaron la deformación del eje temporal y el riesgo de depender del inicio. Se adoptaron el eje fijo, la prueba con pesos espaciales constantes, los controles de ruido y el intercambio de finales. Las decisiones y las mediciones corresponden a este laboratorio.

El [simulador](simular34.py) permite que la reflexión se mueva sobre el pulpejo mientras varían exposición, balance de blancos, pose, compresión, vecino y duración grabada. La física de las colas de formación y prueba usa funciones distintas. La [representación](red34.py) conserva dos mallas de 5 × 5 puntos, una alineada y otra central, más 36 puntos de falange y una referencia de fondo. Usa diferencias de logaritmos de color, desplazamiento, calidad y una máscara de observación en 72 tiempos fijos entre 0,30 y 13,70 s. La rama nueva limita sus observaciones a 14 s. El localizador original y la comprobación de reposo sí pueden consultar el final de la grabación. Sigue pendiente estudiar colas de 20 s con señal útil.

Se entrenaron cuatro variantes de 105.555 parámetros, cada una con tres semillas y 18 épocas sobre 8.280 trayectorias. Los modelos aprenden la distribución temporal del cruce, la probabilidad de que aún falte recuperación, la curva de déficit y la presencia del fenómeno. Cada lector ve un solo archivo. La [combinación](datos/Politica.json) se eligió en [desarrollo](datos/Seleccion.json) con validación por familias. Un peso aprendido según la señal óptica y el desacuerdo entre relojes modula la corrección frente a 33. El [registro de los pesos](congelado34.sha256) precede a la puntuación.

| Variante sobre las mismas 788 cifras | Aciertos | Error medio | P95 al cambiar el ruido en los mismos 236 pares |
|---|---:|---:|---:|
| 33 | 279 | 1,24 s | 1,01 s |
| Promedio sin posición de cada zona | 358 | 0,94 s | 1,80 s |
| Pesos fijos en el tiempo | 378 | 0,91 s | 2,05 s |
| Mapa dinámico | 406 | 0,84 s | 2,11 s |
| Mapa con pérdida entre parejas de duración | 366 | 0,91 s | 1,83 s |
| Combinación fijada antes del examen | 346 | 0,92 s | 1,40 s |

El mapa dinámico acertó más veces, con mayor inestabilidad ante ruido. Se conserva como comparación. Tampoco se sustituyó el resultado principal después de conocer el examen. Con la admisión ampliada, el p95 fue 1,38 s sobre 260 pares. De las 384 repeticiones, en 32 cambió la decisión de emitir cifra, frente a 31 con el lector 33.

### Dedo, sitio y retirada

En [140.455 observaciones visibles](datos/sitio.json), desde al menos 0,50 s y una vez que salió el operador, el centro se mantuvo sobre el dedo correcto en las 835 lecturas. En 819 permaneció siempre en el área cuya amplitud local alcanza al menos la mitad del máximo de la huella. En 660 ambas rejillas mantuvieron al menos el 95 % de las muestras sobre el dedo. Estas comprobaciones usan la geometría oculta tras medir. La oclusión impide observar directamente qué tejido hay debajo del guante.

Al contrastar la [atención con la geometría](datos/atencion.json) en 58.480 instantes se promedió el soporte geométrico de ambas rejillas y después se dio el mismo peso a cada video. La zona de mayor amplitud recibió 67,7 % del peso uniforme, 83,0 % con el mapa fijo y 82,2 % con el dinámico. El dinámico asignó menos de la mitad del peso a esa zona al menos una vez en 113 videos, frente a 20 con el fijo. En tres videos, el peso sobre el vecino superó el 5 % en algún instante. La atención es una parte del cálculo y no demuestra por sí sola el origen de una predicción.

La localización de la retirada tuvo error medio de 0,006 s y p95 de 0,033 s. El error medio al colocar el final en la línea del video fue 0,932 s. Entre los rechazos destacan 196 pérdidas de seguimiento y 22 huecos temporales aislados. La ampliación por contorno y flujo produjo dos falsas alarmas en [calibración](datos/Calibracion.json) al situar la retirada más de 0,7 s antes. Exigir acuerdo con una ráfaga de movimiento y con el flujo relativo bloqueó ambas. En el examen, la vía por contorno no añadió cifras. Las 47 nuevas proceden del análisis de señal con testigo de reposo y retirada confirmada.

### Sensibilidad al final

Se comprobaron 192 pares de MP4 con prefijo idéntico antes de separar las duraciones. En los 62 pares finos admitidos por 34 la diferencia media pasó de 0,97 s en el simulador a 0,07 s en la estimación. Acertó el orden en 38. La pendiente fue 0,073 con intervalo del 95 % de −0,030 a 0,167. Una pendiente de 1 sería ideal y la meta del límite inferior era 0,70. En 70 pares de separación amplia la pendiente fue 0,451.

En el [ensayo de intervención](datos/colas-prueba.json) sobre 64 pares amplios aceptados también por 33, la pendiente del mapa dinámico pasó de 0,522 a −0,011 al congelar el color final y a −0,501 al intercambiarlo. En 55 pares finos fue apenas 0,056 con el color observado. Las intervenciones afectan los canales de color ya registrados y conservan movimiento y soporte. El modelo usa información tardía, pero responde poco a cambios pequeños. El contraste directo de pulpejo y falange acertó el orden de 62/64 pares amplios y 38/55 finos. Véanse también los [pares lentos de 33](datos/colas-lento.json).

## Transferencia

| Banco | Comparador | Lecturas antes → después | Aciertos antes → después | Error medio antes → después | Alarmas en ambos |
|---|---|---:|---:|---:|---:|
| [Examen de 33](datos/anterior.json) | 33 | 869 → 899 | 479 → 502 | 0,70 → 0,68 s | 0/1.568 |
| [Examen histórico de 31](datos/historico.json) | 31 | 1.489 → 1.489 | 725 → 709 | 0,88 → 0,87 s | 7/1.176 |
| [Muestra inédita del generador de 31](datos/transferencia.json) | 31 | 388 → 388 | 163 → 155 | 1,02 → 0,99 s | 5/360 |

En los dos últimos bancos se respetó la admisión de 31 y se usó el reloj específico para esas trayectorias. La selección de ese reloj depende del banco conocido. No hay un clasificador automático de tipo de cámara. Aplicar directamente la mezcla moderna al histórico dio solo 657 aciertos. En la misma comparación histórica 33 obtuvo 663. Las alarmas previas se conservaron por clave. Los resultados históricos son descriptivos. Otros contrastes se conservan para los [lentos](datos/lentos.json) y [finales cercanos](datos/finos.json) de 33.

## Réplica con dos realizaciones del ruido

Después del examen principal se registró un [segundo protocolo](Replica.md). Las 160 manos de aula produjeron 960 gemelos de formación. En 722 pares se pudo seguir el pulpejo en los dos videos. El mismo tejido, luz y movimiento se codificaron con otro ruido de sensor. Se entrenaron tres redes más con [una penalización al desacuerdo](gemelos34.py), manteniendo el presupuesto de pasos. Se guardaron sus [huellas digitales](replica34.sha256) antes de puntuar. El cálculo sigue recibiendo un solo video cada vez.

La [réplica](datos/replica.json) reunió 1.920 MP4 de 224 familias nuevas, con 768 recuperaciones, 896 controles y 256 repeticiones de ruido. Se mantuvo la misma admisión entre las tres variantes de 34. Se omitió el contorno.

| Lector | Cifras | Cobertura | Aciertos | Entre cifras | Sobre todas | Error medio absoluto | P95 del error | Alarmas |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 33 | 518 | 67,4 % | 172 | 33,2 % | 22,4 % | 1,20 s | 3,28 s | 2/896 |
| 34 combinado | 538 | 70,1 % | 218 | 40,5 % | 28,4 % | 0,89 s | 2,76 s | 2/896 |
| 34 mapa dinámico | 538 | 70,1 % | 256 | 47,6 % | 33,3 % | 0,83 s | 2,64 s | 2/896 |
| 34 entrenado con gemelos | 538 | 70,1 % | 267 | 49,6 % | 34,8 % | 0,76 s | 2,45 s | 2/896 |

En las 518 maniobras que ya se medían, el reloj con gemelos acertó 260 veces frente a 172 de 33. En las 20 nuevas acertó 7. Frente a 33, el intervalo del 95 % del incremento en aciertos sobre todas las maniobras fue de 8,1 a 16,8 puntos y el del cambio en error medio fue de −0,56 a −0,32 s.

La nueva red cumplió las cuatro condiciones puntuales de la réplica. En 171 pares que mantuvieron la admisión el p95 de la diferencia por ruido bajó de 1,69 s con el mapa dinámico a 1,35 s con gemelos. Su intervalo para el cambio fue de −0,86 a +0,15 s, por lo que la ventaja en estabilidad sigue incierta. El combinado obtuvo 1,33 s y 33 obtuvo 0,97 s con su propia admisión. En 48 pares de finales próximos el reloj con gemelos respondió con apenas 0,13 s en promedio a 1,01 s de diferencia simulada. Su pendiente fue de 0,161, lejos de la meta. Esta variante se ofrece como comparación sin intervalo propio.

### Dos falsas alarmas heredadas

Ambos lectores midieron los mismos dos controles de la familia 670056, con guante, tres dedos y un foco móvil. Uno incluía además un cambio en el dedo vecino. El origen del reloj coincidió con la retirada en ambos casos. A diferencia de los fallos de calibración, reforzar el inicio no explica la falsa señal. En [seis intervenciones posteriores](datos/alarmas.json), al retirar solo el foco móvil desaparecieron ambas alarmas. Al quitar solo el destello fijo persistió la del vecino activo. Al quitar los dos brillos desaparecieron ambas. Una sola familia no demuestra que esa sea la causa de todas las alarmas. No se ajustó ningún umbral con estos videos.

### Decisión de la ronda

La [relectura descriptiva](datos/posterior.json) con el reloj de gemelos dio 435 aciertos sobre las 835 cifras del primer examen. El mismo reloj, aplicado sin enrutamiento a los históricos, bajó a 609 frente a los 725 de 31, y a 145 frente a 163 en la prueba independiente del generador de 31. La arquitectura conjunta mejora en los bancos nuevos y falla el criterio general de transferencia. Se mantiene en investigación. El siguiente experimento debería separar la trayectoria del brillo del tejido a lo largo de la grabación y contrastar una cola más larga en nuevas familias. La evaluación en videos reales necesita referencias independientes de retirada, identidad y recuperación.

## Ejecución local

La ronda generó 10.104 MP4 para formación, selección, calibración, controles y evaluación, además de seis contrafactuales de diagnóstico. Se conservaron las cachés y dependencias de [33](../Piloto33/README.md) y de las rondas anteriores. Los pesos, videos y trazas permanecen locales en `build/r34`. Una clonación del repositorio por sí sola no contiene estos archivos.

Desde la raíz del repositorio se puede comprobar el experimento original y abrir un video local con el lector de investigación.

```bash
export PYTHON="$PWD/../work/env/bin/python"
cd Research/Espacio34
./verificar.sh
. ./entorno.sh
"$PYTHON" analizar34.py /ruta/al/video.mp4 --rescate --comparar --mapa /tmp/pesos34.json
"$PYTHON" demostracion34.py /tmp/Pulpejo.html
"$PYTHON" resumen34.py /tmp/Capilar34.svg
```

Por defecto se preserva la admisión de 33 con su rescate. La opción `--rescate` añade la recuperación por señal de 34. La vía `--contorno` queda desactivada por defecto y se incluye solo para repetir el ensayo principal. Con `--comparar` se muestran el mapa dinámico y el reloj de gemelos por separado, sin sustituir la cifra principal. Con `--mapa` se guardan pesos espaciales en un archivo nuevo. El video se lee hasta 40 s. El análisis requiere al menos unos 10 s de seguimiento y suficiente soporte temporal.

El ejemplo interactivo usa dos videos de desarrollo de la misma escena, elegidos para ilustrar un acierto y un error. El anillo marca el centro de la malla alineada, con una escala ilustrativa. La reproducción recorre instantes muestreados. La gráfica de resultados usa los JSON incluidos en Git.

El [cronometraje exploratorio](datos/coste.json) tras calentamiento, alternando el orden en diez archivos de selección y con dos hilos de PyTorch, dio medianas de 0,264 s para 33 y 0,272 s para 34 con recuperación por señal. La red de gemelos y la exportación de pesos estaban desactivadas. Esta medición local no estima el coste de ejecución en un iPhone.

Para reconstruir se usa `./reproducir.sh` en una copia con el entorno y los bancos previos y sin resultados existentes de 34. El entrenamiento en MPS puede producir pesos y resultados diferentes. Los hashes publicados y las pruebas de regresión corresponden a esta ejecución. En los CSV, `T` es cero en controles, `rep=True` identifica repeticiones y una estimación vacía indica abstención. `base` corresponde a 33, `comun` al combinado sobre esas mismas lecturas y `total` incluye las nuevas admisiones. En la réplica, `dinamico` y `estable` son estimaciones sobre las mismas claves que `total`. Los intervalos de `radius` corresponden solo al combinado.
