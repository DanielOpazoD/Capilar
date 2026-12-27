# Capilar 545 · ¿Cuánta superficie del pulpejo conviene medir?

[Explorar el mapa](Capilar545.html) · [Protocolo inicial](Plan.md) · [Réplica prefijada](Replica.md) · [Tomas individuales](Confirmacion545.csv) · [Desglose por mano y método](Confirmacion545.json)

**Conclusión.** La malla actual deja sin muestrear cerca de la mitad de la huella programada. Una malla densa con selección de tejido por señales del contacto recupera gran parte de esa superficie, aunque la ganancia en aciertos temporales no se reprodujo en las 64 manos adicionales. Conservar el motor actual. Estudiar la malla amplia como canal auxiliar cuando se pierde información del color. El estudio es técnico y no valida una medición clínica.

## 1. Superficie cubierta

La malla de 544 contiene 25 parches, cada uno con 25 muestras de color, y usa ocho referencias de falange. Los centros llegan a ±0,56 radios estimados. Cada parche se extiende otros 0,11 radios por lado. Al separar más los mismos 25 parches se dejan huecos mayores. Intercalar puntos para obtener 81 zonas mantiene los límites. La cuadrícula amplia llega a ±0,84 radios, además del ancho de cada parche.

| Distribución | Huella cubierta | Zona intensa cubierta | Parte de la superficie medida que pertenece a la huella |
|---|---:|---:|---:|
| Un parche central | 2,1 % | 4,5 % | 100,0 % |
| 25 originales | 46,4 % | 59,0 % | 91,0 % |
| 25 más separados | 26,5 % | 27,8 % | 55,9 % |
| 81 centrales | 70,3 % | 93,9 % | 92,6 % |
| 169 amplios | 94,2 % | 98,1 % | 65,2 % |
| Selección estimada entre 169 | **89,5 %** | **98,0 %** | **87,5 %** |

Promedios de las 864 tomas del examen inicial. Se integra la unión de los cuadrados en la imagen, sin duplicar solapamientos. Es una aproximación de superficie de muestreo, no el recuento de píxeles independientes o de canales utilizables. La huella se define en el simulador por pertenencia al dedo objetivo y peso espacial de al menos 0,1. La zona intensa usa al menos 0,5. Son definiciones del generador, sin medición de la fuerza real. Una máscara de referencia cada 0,1 s permite auditar el anclaje a 0,6 s tras el inicio detectado y el transporte posterior. El mapa interactivo ilustra la primera mano, curva completa, CRF18. Los porcentajes corresponden al grupo.

En la réplica, las coberturas respectivas del original, 81 centrales, 169 amplios y selección estimada fueron 46,7 %, 71,0 %, 93,3 % y 88,9 %. En las primeras 96 manos, la malla original con el centro geométrico verdadero de la zona intensa cubrió 47,0 % de la huella, frente al 46,4 % observado. Desplazar ese centro en 0,2 y 0,4 radios redujo la media al 44,1 % y 37,7 %. Se promediaron cuatro direcciones. El centro verdadero solo se usa en este diagnóstico.

El estimador de huella es un conjunto de árboles que usa el movimiento del operador, geometría, cambios de color y textura hasta el anclaje. Produce un peso para cada zona. La posición y el peso se fijan antes de estudiar el resto de la curva. No se confunde el contorno del dedo que tapa con una medición de presión. La referencia de compresión verdadera solo se utiliza para aprender en 24 manos históricas y para evaluar. Ver [estimador](huella545.py) y [malla](malla545.py).

## 2. Efecto en el T90 con el reloj de 544 congelado

Ventana principal de 1,7 a 2,2 segundos desde el comienzo de la retirada. Acierto exige cruce programado visible, error absoluto menor de 0,5 s y tejido correcto. La comparación directa de 25 parches más separados no emitió ninguna cifra en el primer examen. Después de evaluar la geometría se programaron dos proyecciones a las 25 entradas del motor de 544, una con 81 zonas centrales y otra con la huella estimada sobre 169 zonas. Ambas mantienen las referencias, los modelos, la escala temporal y los límites de confianza. Se fijaron antes de generar la réplica.

| Banco | Variante | Aciertos / cruces | Manos con acierto | Error medio absoluto entre las emitidas | FP / controles | Anticipos |
|---|---|---:|---:|---:|---:|---:|
| Exploración | Original | 16/186 | 10 | 0,154 s | 0/576 | 0/102 |
| Exploración | 81 centrales | 19/186 | 11 | 0,143 s | 0/576 | 0/102 |
| Exploración | Huella | 19/186 | 11 | 0,160 s | 0/576 | 0/102 |
| Réplica | Original | 6/129 | 4 | 0,072 s | 0/384 | 0/63 |
| Réplica | 81 centrales | 5/129 | 3 | 0,070 s | 0/384 | 0/63 |
| Réplica | Huella | 6/129 | 4 | 0,095 s | 0/384 | 0/63 |

No hubo cifras sobre tejido erróneo en estas tres variantes. La auditoría requiere que el centro esté en la huella y al menos 80 % de posiciones del soporte pertenezcan al dedo objetivo en 80 % de las muestras válidas desde 0,6 s. Esto admite pérdidas transitorias y no garantiza identidad material exacta. La selección puede cambiar el conjunto de casos del error medio. Un control detenido antes de T90 o sin blanqueamiento nunca debe arrojar cifra. Un anticipo es una emisión antes de que haya ocurrido un T90 posterior. Las abstenciones se cuentan en la cobertura. Ningún brazo emite prolongaciones.

En la muestra inicial, la proyección de huella ganó tres tomas sin perder ninguna. En la réplica ganó una y perdió una. Su diferencia neta en la réplica fue 0 con intervalo de −3 a +3 tomas, remuestreando 10.000 veces manos completas. Los 81 parches ganaron cuatro y perdieron uno al principio, luego perdieron uno sin recuperar ninguno. No se cumplió el criterio de promoción. Cero errores en los controles observados no garantiza ausencia de errores futuros. La repetición de la versión original con la función completa coincidió en las 1.440 decisiones, [registro](Cotejo545.json).

En siete de las 160 manos el inicio estimado cayó en el primer fotograma. Se mantuvieron en el examen, sin emisión. La evaluación geométrica usa la máscara disponible más próxima y es menos fiable en estos casos. Al excluir estas manos en un análisis de sensibilidad, la cobertura de huella pasó de 47,4 % a 91,1 % en el examen inicial y de 48,1 % a 91,8 % en la réplica.

## 3. ¿Aporta información la posición del cambio?

Se hicieron pruebas auxiliares con la misma arquitectura de árboles para cada representación, por separado del lector de 544. En 185 cruces visibles con soporte común, la siguiente tabla fuerza una predicción incluso si el sistema se abstendría. La última columna es la proporción de pares en que el lector ordenó por encima de su control detenido a la curva completa del mismo dedo y códec, con medio punto por empate. Ese orden no sustituye la detección automática del T90.

| Representación | Error forzado | Orden de pares |
|---|---:|---:|
| 25 originales | 0,246 s | 65,9 % |
| 25 separados | 0,285 s | 66,2 % |
| 81 centrales | 0,236 s | 66,8 % |
| 169 sin seleccionar | 0,279 s | 64,6 % |
| Huella ponderada | 0,236 s | 68,6 % |
| Huella y gradientes | 0,226 s | 73,8 % |
| Huella y gradientes con posiciones mezcladas | 0,221 s | 74,3 % |

Se comparan el núcleo y la periferia, arriba y abajo, izquierda y derecha y el instante en que se alcanza la mitad del cambio visible por anillo. Este instante depende de cuánto se observa y no se interpreta como T50 fisiológico. La permutación conserva las curvas locales y su ponderación, cambia su posición para las diferencias espaciales y se reentrena el modelo auxiliar. El cambio de orden entre gradientes reales y mezclados fue −0,5 puntos porcentuales, intervalo del 95 % de −6,3 a +5,2 puntos por mano. La variación entre zonas sigue siendo una hipótesis útil. El sentido radial de propagación no quedó demostrado.

En cuatro ensayos artificiales con 256 repeticiones cada uno el desfase mediano entre borde y núcleo fue +0,313 s para propagación hacia fuera, −0,314 s hacia dentro y aproximadamente cero sin desfase. Sin cambio, no apareció una mitad medible. La permutación suprimió el sentido. El generador de video combina 13 curvas con latencias y escalas distintas, sin garantizar una onda radial. Estas pruebas comprueban el cálculo, no que ocurra ese patrón en una persona.

El modelo auxiliar de huella agregado emitió tres falsos positivos y el de un parche emitió uno. El de gradientes solo dio dos aciertos con su filtro. Se descartan como reemplazos. No confundirlos con las proyecciones congeladas de la sección anterior. [Detalle de los brazos](Resultados545.json) y [mediciones por toma](Mediciones545.csv).

## 4. Alcance y reproducción

Los bancos cortos se construyeron con el mismo generador. Por mano hay tres evoluciones del objetivo, una completa, otra detenida al 89 o 89,5 % y una sin blanqueamiento. Se codifican en RGB y H.264 con CRF 18 y 28. Nueve videos no equivalen a nueve sujetos. Se respetó la separación por mano y se excluyó la reserva 2.1.5. Los 24 casos para ajustar la máscara son históricos y también se usaron en 544 para validación. Otras 144 manos entrenan los relojes auxiliares y 160 calibran los límites. La evaluación usa 96 y 64 manos nuevas. Los recortes se extraen de archivos más largos ya codificados. Este diseño no demuestra eficacia en grabaciones reales de iPhone.

El piloto se ejecutó en el Mac, con revisión de Fable 5.2 en el ajuste Extra. Sus propuestas incluyeron separar densidad y tamaño, desplazar el centro, distinguir oclusión de compresión, contrastar el desfase por anillos y permutar los mapas. No se hizo una serie de atenuación controlada antes de la compresión del video. Un antecedente metodológico sitúa la región de análisis dentro de la zona blanqueada en espectroscopia de reflectancia. Emplea otra adquisición y otra definición de recuperación. [Protocolo de espectroscopia de reflectancia difusa](https://pmc.ncbi.nlm.nih.gov/articles/PMC5755519/).

Una toma privada de desarrollo demostró que seleccionar bien el centro es anterior al problema de la extensión de la malla. Se hizo una lectura exploratoria con centro geométrico, por separado del centro fallido de la red. No hubo referencia manual ni cifra de T90. El visor local de esa toma queda fuera de Git y del paquete de investigación.

### Repetición desde matrices

Desde Research/Huella545 del ZIP, con Python 3.12, NumPy, OpenCV, PyTorch y scikit-learn. Se incluyen las matrices sintéticas de características, las decisiones congeladas por toma, los pesos de 544 y el ejemplo de máscara. Se vuelven a entrenar los relojes auxiliares y se repiten las comparaciones. La regeneración de los videos y los análisis desde píxeles requieren el repositorio completo y los bancos históricos.

```sh
export PYTHONPATH="../Ciclos540:../Ciclos528:../Ciclos534"
python3 -B -m unittest pruebas545
python3 -B evaluar545.py
python3 -B confirmar545.py
python3 -B panel545.py
```

La siguiente prueba propuesta es medir por separado la calidad de cada canal y combinar señales de las mismas posiciones durante toda la ventana, con un control que apague el cambio del pulpejo y mantenga intacto al vecino. Mantener una rama de abstención ante centro dudoso. Comprobarlo en más grabaciones reales con anotaciones independientes antes de trasladarlo al teléfono.
