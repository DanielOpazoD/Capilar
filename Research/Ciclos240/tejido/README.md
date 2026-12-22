# Capilar 241 · ¿Ayuda medir el verde en 25 zonas?

**El mapa localizó mejor el tejido en los cuatro ambientes simulados. Falló el criterio de seguridad ante oclusiones parciales.** Se conserva como instrumento de investigación. Una cuadrícula de 25 zonas puede producir un mapa convincente aun cuando parte del tejido observado sea otro dedo. En los videos dorsales, el verde directo perdió estabilidad ante el movimiento mientras el cociente entre verde y azul la ganó. Este ensayo no calcula un T90.

[Protocolo fijado antes de la transferencia](Protocolo.md) · [Resultados por condición y método](Resultados.json) · [Implementación del mapa](mapa241.py)

## Cómo se sigue una zona

La entrada es un cuadro de referencia, el centro de interés en píxeles y un vector de un radio de longitud dirigido hacia la falange. La clase Map241 registra cada cuadro directamente contra la referencia. El seguimiento usa una imagen normalizada en tamaño y orientación. El color se extrae de las muestras de la imagen a resolución nativa. El algoritmo sigue el relieve de verde y azul con flujo óptico de ida y vuelta. Contrasta la propuesta con una retícula auxiliar de movimiento, admite curvatura y deformación radial y verifica la textura local. La calidad combina correlación y discrepancias de posición. Un valor de calidad de 0,8 no equivale a una probabilidad del 80 %.

Las dos disposiciones son 13 puntos en anillos y 25 en cuadrícula. Cada una necesita una mayoría de puntos con seguimiento. Hay dos testigos de 15 puntos sobre el eje de la falange, a unos 2,25 y 4,37 radios. Cada testigo sigue su propio desplazamiento. Pueden desplazarse fuera de la zona útil o participar del mismo cambio de color. La amplitud medida es el cambio de logaritmo natural del verde aproximado en luz lineal, con exponente fijo 2,2. No representa concentración de hemoglobina.

La combinación adaptativa contrasta la dispersión local del azul con el cambio del verde lejano. Utiliza el verde directo con cambios pequeños, resta el testigo lejano cuando el azul acompaña su variación y emplea el logaritmo de verde/azul si hay mayor heterogeneidad. La regla se diseñó sobre el piloto, cuya deriva de cámara cambia verde y azul juntos. La cuarta condición somete esa hipótesis a una prueba en la que solo cambia el verde.

## Transferencia interna en 40 personas

Se emplearon 30 personas para el piloto y otras 40 del banco de desarrollo para la transferencia. Las fotografías de 11K Hands aportan anatomía y textura. El movimiento, la luz y la variación del tejido se generaron por cálculo. Se evaluaron 19 instantes por persona en 41 puntos independientes de ambas retículas. Cada fila representa 31.160 evaluaciones espaciales correlacionadas. Una abstención queda dentro del denominador. Se exige simultáneamente menos de 1 px de error de posición y menos de 0,015 de error absoluto de log verde frente a la señal simulada.

| Situación | Error de posición 13 → 25 en px | Aciertos adaptativos 13 → 25 | Personas con más / menos aciertos |
|---|---:|---:|---:|
| Luz fija | 0,244 → 0,216 | 24.580 → 26.198 | 34 / 4 |
| Deriva cromática | 0,244 → 0,218 | 17.903 → 18.945 | 31 / 9 |
| Deriva, sombra y reflejo | 0,285 → 0,252 | 8.817 → 9.100 | 23 / 17 |
| Deriva solo en verde | 0,244 → 0,217 | 4.133 → 4.426 | 29 / 9 |

El error de posición es medio entre las lecturas disponibles. También disminuye al comparar solo los puntos que ambos métodos admiten. En luz fija, separar el movimiento afín antes de interpolar la deformación residual redujo el error de la cuadrícula de 0,300 a 0,216 px. El cambio de anillos a cuadrícula modifica tanto la cantidad como la distribución de muestras. Estas cifras no permiten atribuir la mejora únicamente a tener más puntos.

| Aciertos del mapa de 25 | Verde directo | Testigo cercano | Testigo lejano | Verde/azul | Adaptativo |
|---|---:|---:|---:|---:|---:|
| Luz fija | 26.410 | 13.790 | 16.010 | 22.455 | 26.198 |
| Deriva cromática | 1.786 | 13.767 | 16.057 | 9.161 | 18.945 |
| Deriva, sombra y reflejo | 1.283 | 2.446 | 1.873 | 9.100 | 9.100 |
| Deriva solo en verde | 1.794 | 13.666 | 16.014 | 1.844 | 4.426 |

**El testigo lejano fue el más útil cuando solo cambió el verde de la cámara.** Ante ese cambio, el azul local apenas se mueve y la regla puede tomarlo como prueba de estabilidad. El testigo lejano también tiene un costo de cobertura. En esa condición admitió 16.437 puntos de 31.160, de los cuales 16.014 cumplieron ambas tolerancias. Conviene registrar y verificar las ganancias de cámara y contar con una referencia independiente antes de seleccionar un método por video.

## Movimiento en videos de desarrollo

Se reutilizaron 18 videos dorsales de 230 que pueden compartir personas. En 108 cuadros se comparó la lectura original con la de una copia girada y desplazada. Se mide estabilidad, sin conocer el movimiento real ni el color fisiológico verdadero. En ambas disposiciones se compara el resumen de las zonas visibles del mismo cuadro. Si cambia el conjunto de zonas visibles también puede cambiar la mediana.

| Señal | Pares legibles 13 → 25 | Cambio absoluto medio en pares comunes 13 → 25 | Pares estables de 108 |
|---|---:|---:|---:|
| Verde directo | 100 → 103 | 0,00162 → 0,00300 | 96 → 97 |
| Testigo cercano | 97 → 97 | 0,00366 → 0,00472 | 90 → 91 |
| Testigo lejano | 50 → 50 | 0,00317 → 0,00432 | 47 → 45 |
| Verde/azul | 100 → 103 | 0,00281 → 0,00177 | 97 → 103 |
| Adaptativo | 100 → 103 | 0,00241 → 0,00338 | 93 → 97 |

## Controles de identidad

En la transferencia, ambos diseños rechazaron 40 sustituciones completas y 40 oclusiones por guante simulado. Al sustituir media región por la piel de otro dedo, el anillo admitió 1 de 40 cuadros con 3 puntos ocultos. La cuadrícula admitió 2 de 40 con 6 puntos ocultos. Son fallos de seguimiento y no se verificaron falsos positivos temporales.

**Exploración posterior separada.** En las 30 personas piloto se probaron ocho orientaciones nuevas de oclusión, con otro emparejamiento de operadores, rotación y desplazamiento. La nueva regla pide un punto fiable en cada cuadrante al menos a 0,20 radios de ambos ejes. Para 25 zonas conservó las 240 poses descubiertas y bajó las aceptaciones de 14 a 0 entre 480 imágenes parcialmente ocultas. Para 13 zonas, las poses descubiertas leídas bajaron de 240 a 224 y las aceptaciones parciales de 21 a 0. La regla se formuló tras observar el fallo de transferencia. Queda pendiente contrastarla en nuevos sujetos antes de incorporarla. No se modificó la prueba sellada ni el lector de T90.

## Uso y auditoría

El ejemplo supone imágenes BGR de 8 bits con la misma resolución. Elegir un centro y un eje válidos requiere una localización anatómica previa.

```python
from mapa241 import Map241, GROUPS

reader = Map241(reposo, centro_xy, vector_hacia_falange)
sample = reader.read(cuadro)
area = GROUPS["mapa"]
validas = sample.valid[area].reshape(5, 5)
verde = sample.green[area].reshape(5, 5)
calidad = sample.quality[area].reshape(5, 5)
```

Utilizar los valores de verde únicamente en las celdas marcadas válidas. El visor local descarta los primeros 0,42 s tras la retirada por posible oclusión. Como referencia usa el primer cuadro disponible desde 0,58 s tras la retirada. Por eso un mapa puede resumir cambios relativos sin estimar el nivel de reposo. Se puede elegir una zona para seguir su curva, superponer los testigos y comparar cuatro señales. La salida privada contiene medidas por zona y una referencia relativa al archivo de video local. No se incluyen grabaciones personales ni resultados personales en el repositorio.

Desde esta carpeta, ejecutar `python3 -B auditar241.py` con NumPy. Para las 8 pruebas de mapa, añadir OpenCV y ejecutar `python3 -B pruebas241.py`. Datos.npz guarda matrices de errores y diferencias sin imágenes. Los ejes de scores son persona, instante, luz, disposición, punto de prueba e indicador. El último eje contiene error geométrico, errores de verde directo, cercano, lejano y azul, error geométrico sin ajuste afín y error del selector. Las ausencias se representan con NaN. invalid registra admisión de cuadro y número de puntos ocultos admitidos. video_delta contiene diferencias por archivo, instante, disposición y señal. apoyo_control registra admisiones en la exploración posterior por persona, giro, condición, disposición y regla.

Para regenerar las matrices se necesitan el repositorio de investigación y los materiales locales públicos de desarrollo de 64 y 156. En una copia de trabajo desde la raíz del repositorio se puede ejecutar lo siguiente.

```sh
P="$PWD/build/r63/verificar/.venv/bin/python"
W="$PWD/build/ciclos240/tejido"
mkdir -p "$W"
cd Research/Ciclos240
. ./entorno.sh
cd tejido
export PYTHONPATH="$PWD:$PWD/../../Ciclos228/tejido:$PYTHONPATH"
for parte in piloto prueba video
do
  "$P" -B -W error medir241.py "$parte" "$W/$parte.npz"
done
"$P" -B -W error apoyo241.py "$W/apoyo.npz"
"$P" -B -W error auditar241.py --exportar "$W"
```

Con las dependencias de 228, `privado241.py entrada.mov salida.html` genera el visor privado. `node comprobar241.cjs salida.html` comprueba en Chrome sin conexión los controles para anchos de 390 y 1120 px con Playwright Core y una grabación compatible.
