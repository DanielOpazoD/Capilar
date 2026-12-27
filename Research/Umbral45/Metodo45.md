# Cómo se midió Capilar 45

**Objeto de la prueba.** Medir los segundos entre el primer movimiento de retirada del operador y la recuperación del 90 % del color simulado en la zona comprimida del mismo pulpejo. La confirmación es otra fecha. Se permite mirar hacia atrás dentro del video disponible en ese momento. La duración de la presión no fija el cronómetro. El control de reposo previo puede descartar una propuesta. Ningún reloj nuevo recibe el color de reposo.

## Qué se puede distinguir

En dos videos de la misma mano se mantienen la iluminación, la cámara, el operador, el movimiento, los dedos vecinos y la compresión del archivo. El tejido puede seguir recuperándose o detenerse. El generador conoce el instante del cruce. En mediciones de personas ese dato no existe en la entrada y este experimento no establece cómo obtener una referencia clínica.

Antes de la divergencia, los dos videos ofrecen exactamente las mismas observaciones. Cuando el cambio de color posterior es pequeño frente al ruido y la iluminación, dos terminaciones cercanas pueden seguir pareciéndose. Comparar el orden de dos puntuaciones conociendo que hay una positiva y otra negativa es más sencillo que medir un video aislado. Contamos las parejas en que se confirma el cruce correcto y se descarta el otro. Dos abstenciones no resuelven la pareja.

## Motor y separación de datos

1. **Identidad.** El lector heredado busca contacto, pulpejo y retirada en visitas sucesivas. Una segunda plantilla sigue el mismo lugar desde el primer anclaje fiable, entre los segundos 7 y 13 del archivo. Relee 25 regiones de contacto, 25 de punta, dos grupos de 18 sobre la falange y el fondo. Se comprueba el acuerdo de posición y retirada entre el ancla y las nuevas visitas. La auditoría con la geometría conocida solo evalúa la localización inferida del contacto. No demuestra identidad perfecta de cada píxel durante toda la toma.
2. **Señal.** En cada parche se separan el brillo y los cocientes logarítmicos de color. El cambio se calcula antes de resumir espacialmente. Se conservan 90 posiciones de 104 rasgos, cada 0,4 s, en ventanas de hasta 0,8 s con máscara de soporte. Una aproximación de rango uno en 68 parches comprueba si hay un patrón de cambio dominante tras descontar la componente común de luz.
3. **Reloj y evidencia.** Tres redes temporales convolucionales estiman déficit, dispersión y estado de la recuperación. Otras tres comparan pares de ventanas de la misma huella, sin fechas. Al invertir el par cambia el signo de la diferencia y se conserva la incertidumbre. Dos entradas idénticas dan avance nulo. Un conjunto de 176 árboles combina estas señales con los relojes de 44. Su puntuación se usa para seleccionar propuestas y no es una probabilidad clínica. Se mantienen los relojes breves de 44 para cierres de hasta 5 s.
4. **Aprendizaje.** Se entrenaron seis redes en 1.365 trayectorias con ancla y origen admisibles, de 427 manos históricas, con 118.786 posiciones útiles. Hubo 422 recuperaciones continuas, 216 reanudaciones, 422 detenciones parciales, 158 detenciones tras el cruce y 147 controles. Se ajustó la política con 600 videos de 180 manos de 44 en seis particiones por mano. Cada puntuación de desarrollo excluye los videos de esa mano al ajustar el clasificador. Se utilizó otra serie histórica de 180 manos para la escala de error. Se revisaron también 540 clips breves. Los resultados históricos ya se conocían.
5. **Examen general.** En 192 nuevas manos, cada familia incluye una recuperación continua de 10 a 24 s, una detención en 88 o 89 %, otra en 90 o 91 % y una reanudación o un control sin blanqueamiento. El primer banco frena bruscamente y el segundo desacelera. El T90 es el primer cruce de la curva física, incluso cuando coincide con la meseta al 90 %. El operador puede usar guante y se ven dos o tres dedos. Los MP4 duran 40 s. Los análisis con menos tiempo usan la primera confirmación disponible y se comprueban por recorte de los archivos con cifra.
6. **Reloj B y contraste C.** Tras abrir el primer banco se entrenó una corrección temporal con la evolución óptica y el desacuerdo de los relojes. B conserva todas las decisiones de 45. C contrasta los cambios entre dos trayectorias con la misma cámara y puede recuperar algunas propuestas de 44. Ambos se evaluaron en el banco gradual. El control que solo usa tiempos recibe la estimación previa de T90 y el tiempo posterior disponible. La estimación previa ya deriva del color. Al ejecutar la comparación se corrigió una omisión de dos columnas en el control combinado y se comprobó que reprodujera B en cada caso. Los pesos y los permisos para emitir se mantuvieron intactos.
7. **D y E.** La primera caída de sensibilidad cerca del 90 % motivó [otro examen](PlanD.md). D compara dos visitas de la misma región y comprueba el resto de la huella cromática en la punta y en dos referencias de falange. La ablación «D sin veto de huella» retira solo esa comprobación adicional. D se volvió a probar [sin reajuste](Replica.md). E se desarrolló con los resultados anteriores y solo se puntúa en la [última serie independiente](Final.md). E compara la persistencia del residuo entre visitas, conserva una vía de 44 con veto y ajusta un reloj específico de detenciones lentas. En ambas variantes las visitas son estimaciones del mismo video y pueden compartir errores. Nunca se introduce el otro video de la pareja en la lectura.
8. **Incertidumbre.** Las bandas son descriptivas. Se usa el percentil de orden superior al 90 % del peor error normalizado por mano entre cierres correctos en el tiempo de confirmación. El factor se multiplica por la dispersión de la lectura. La escala de la vía lenta inicial procede de 52 cifras en 38 manos, la de B y C de 52 manos y la de D de 70. E solo dispuso de 18 manos con cifra apta para la escala y esas series ya se usaron al desarrollar los filtros. Las bandas no protegen de falsos positivos ni garantizan cobertura en nuevas fuentes.

## Puntuación

- El denominador de cobertura incluye todos los videos con T90 real. Una emisión cuenta si el T90 ya ocurrió al confirmar. Solo la primera emisión se evalúa. Un cruce fechado con varios segundos de error puede entrar en cobertura.
- Un acierto exige además error absoluto **estrictamente menor de 0,50 s**. Se informa la media de los errores absolutos solo en las cifras confirmadas tras el cruce y por separado en las lecturas comunes.
- Los falsos positivos incluyen toda cifra sin cruce y toda confirmación prematura. En los plazos se limitan las cifras aprovechables y se conserva el total de falsos del video completo. Las etiquetas de estado sin cifra se contabilizan aparte cuando el lector produce una secuencia de estados. Los comparadores de reloj solo generan un resultado final.
- Cada intervalo de comparación usa 5.000 remuestreos emparejados de manos completas, con reemplazo. Son intervalos descriptivos del simulador. El examen general, los desafíos de frontera y la selección de candidatos corresponden a preguntas diferentes. No se suman para afirmar rendimiento único.
- Se comprueban píxeles y decisiones comunes hasta la divergencia. Se reabre cada cifra de los motores candidatos desde el MP4 original, un corte físico en el instante de confirmación y una versión con todos los cuadros posteriores sustituidos por blanco. Se exige misma fecha de retirada, contacto, radio, vía y confirmación. El tiempo y el ancho de la banda deben coincidir con tolerancia inferior a 0,0001 s. No se reabren todas las abstenciones.
- No se usaron videos personales, la reserva 2.1.5 ni casos clínicos. Los datos de prueba comparten el generador de mano, cámara y tejido con las series históricas. Las pruebas no permiten inferir rendimiento frente a humanos, pieles reales ni cámaras distintas.

## Reproducción local

Los pesos, archivos de video y cachés continúan en `build/r45` junto a los laboratorios anteriores. Git guarda los fuentes, registros de integridad y resultados resumidos. Un clon sin esos insumos no contiene un lector listo para ejecutar. Se necesita el entorno Python del proyecto con NumPy, PyTorch, SciPy, scikit-learn, OpenCV, FFmpeg y un navegador local para comprobar la interfaz.

Desde `Research/Umbral45` se pueden ejecutar estas órdenes con el entorno de la sesión.

```bash
export PYTHON="$PWD/../../../work/env/bin/python"
./verificar.sh
./leer.sh /ruta/video.mp4
./comparar.sh /ruta/video.mp4
```

El primer lector ofrece la política principal de 45. El segundo muestra las alternativas por separado, incluida la de frontera, y reevalúa cada cierre utilizando su propio prefijo. Las variantes de frontera se estudiaron en simulaciones lentas. No deben combinarse tomando la primera cifra disponible.

El orden de cálculo, si se reconstruye el experimento en un directorio independiente, es el siguiente.

- Cargar `entorno.sh`. Preparar los bancos históricos de 43 y 44, incluidos `mixto2` y `breves`. Ejecutar `fuentes45.py`, `preparar45.py`, `entrenar45.py`, `observaciones45.py modelos desarrollo calibracion breves`, `aprender45.py`, `historico45.py calibracion breves` y `sellar45.py`.
- El banco nuevo se crea con `banco45.py`, `entradas45.py` y `pixeles45.py`. El examen de la política principal se ejecuta con `examen45.py brusca` y `auditar45.py brusca`. Tras abrir esa serie se desarrollan las variantes con `ajustarB45.py` y `calibrarB45.py`. Después siguen `examen45.py gradual`, `examenB45.py` y `auditarB45.py`.
- El primer desafío usa `frontera45.py`, `calibrarD45.py`, `examenD45.py` y `auditarD45.py umbral`. La réplica usa `replicaD45.py` y `auditarD45.py replica`. Al final se ejecutan `final45.py`, `prepararE45.py`, `ajustarE45.py`, `examenE45.py` y `auditarD45.py final`.
- Cada etapa verifica los sellos de la corrida correspondiente. Reentrenar en otro equipo puede producir otros pesos. Una nueva corrida requiere sus propios hashes y resultados, conservando los originales para comparación. La verificación local no reentrena ni modifica los resultados de Git.
