# Capilar 235 y 238 · Seguimiento del pulpejo y recuperación del color

**La corrección de color merece otra prueba. Se descarta el rescate de posiciones para el lector de T90.** La corrección reduce el efecto de los reflejos sobre una huella localizada. Una señal que también abarca la referencia de piel puede desaparecer casi por completo al restarla. El motor de T90 y las aplicaciones conservan su comportamiento.

[Protocolo sellado](Protocolo.md) · [Resultados de la prueba](Resultados.json) · [Exploración posterior de amplitud](Contraste.json)

## 235 · Qué parte es real

Sobre la textura palmar de una fotografía por persona de 11K Hands, seleccionada en el grupo de entrenamiento de Fidelidad64, se simularon cuatro secuencias de 40 instantes de 0 a 9,75 s. Treinta personas se usaron para el piloto y otras cuarenta para la transferencia. Son personas ya usadas en el historial del proyecto. En transferencia hay 10 trayectorias de 1,5 a 3 s, 10 de 3 a 6 y 20 de 6 a 8. Cada una tiene una variante que se detiene entre 86,8 y 89,6 % de la recuperación central y una copia de cada rama con reflejo móvil. Hasta que se separan las trayectorias, el generador comprueba igualdad de los cuadros de cada par, incluso al recodificar.

Las fotos aportan la anatomía y la textura. Se simulan la maniobra, el color del tejido, los cambios de exposición, la sombra, el giro, la deformación y el brillo. La huella tiene un núcleo y una periferia con variación espacial de velocidad. El operador se representa con una máscara de textura de otra mano o una superficie azul de guante. Quedan tapadas las anclas al inicio y un borde del operador pasa por el centro a los 0,25 s. La secuencia cubre la retirada y la recuperación a 4 muestras/s, más un cuadro de reposo. La retirada y las posiciones iniciales se dan por conocidas. La compresión H.264 con cuantización fija QP 24 sobre el recorte reducido de 96 × 144 es una prueba de estrés. No reproduce la calidad nativa del iPhone.

## 238 · Resultado por componente

El registro 230 busca relieve y pliegues de la referencia de reposo. El 238 intenta recuperar cuadros perdidos usando el movimiento anterior y exigiendo concordancia del relieve tras deshacer la transformación local. El cálculo de color parte de la relación verde/rojo en luz aproximadamente lineal. La rama corregida mide una referencia proximal, evita saturados cuando quedan suficientes muestras y reduce la contribución de los puntos con exceso de azul respecto del rojo. Esta última relación puede variar también durante el relleno.

Se cuentan los instantes que cumplen a la vez un error mediano inferior a 1 px y máximo inferior a 2 px en las 13 posiciones, y un error absoluto inferior a 0,010 en la variación de log verde/rojo. Cada fila tiene 3040 instantes, incluidas abstenciones. Las ramas comparten los mismos cuadros antes de separarse y los instantes de una persona están correlacionados.

| Condición de giro | 230 y color simple | Solo color nuevo | Solo registro nuevo | Ambos | Nuevos errores de posición con rescate |
|---|---:|---:|---:|---:|---:|
| Luz variable | 1321 | 2331 | 1321 | 2331 | 0 |
| Luz y reflejo | 189 | 1437 | 192 | 1544 | 6 |
| H.264, luz variable | 124 | 133 | 195 | 207 | 175 |
| H.264, luz y reflejo | 0 | 20 | 0 | 24 | 72 |

En 2205 instantes comparables con reflejo y sin recodificar, el error medio absoluto de color baja de 0,05734 a 0,00972. Con el registro original mejoran los aciertos de 39 personas y una empata. En trayectorias de 6 a 8 s con reflejo suben de 101 a 689 aciertos de 1520 posibles. Solo se sostienen 95 lecturas de 3040 con H.264 y reflejo, y 37 de esas lecturas ya tienen un error de posición en el registro original. La mejora del valor medio depende de qué cuadros aún se pueden interpretar.

Ningún método dio lectura en los 160 controles de oclusión completa, 160 de borde o 3120 de sustitución. Son controles de registro. En la rama de rescate aparecieron 253 errores geométricos adicionales. Se incumple así el protocolo y se mantiene el rescate fuera de la aplicación.

Medio segundo después del T90 conocido, en la condición con reflejo directo se ordenaron correctamente las 28 parejas legibles de 40 con la corrección sola, frente a 27 de 28 antes. Con H.264 y reflejo solo se pudo comparar una pareja. Tener las dos trayectorias y la hora del cruce conocidas facilita esta prueba y no permite deducir la capacidad de reconocer un T90 aislado.

En los 18 videos dorsales de desarrollo, distintos del sitio palmar, se compararon 108 pares del mismo cuadro original y su copia con reflejo artificial. Hubo 105 pares legibles en ambos registros. El cambio medio absoluto de color bajó de 0,07760 a 0,01347 al corregir. La posición cambió 0,100 px de media en ese conjunto común. Estos videos pueden compartir personas y no aportan un T90 verdadero. El brillo añadido permite estudiar estabilidad ante una perturbación conocida.

## Exploración posterior · Cuánto color útil se pierde

El promedio puede mejorar por atenuar toda la curva. Para comprobarlo se analizó la pendiente de la señal estimada frente a la ideal en las fotos de transferencia con registro original. Se exigieron diez observaciones y una amplitud ideal superior a 0,05. La pendiente mediana tras corregir fue 0,870 en 39 personas sin brillo añadido y 0,791 en 37 con brillo. Una pendiente de 1 preservaría la amplitud. En los 928 instantes con señal residual mayor que 0,05 sin brillo, el error aumentó de 0,00953 a 0,01354. Con brillo, en 670 instantes bajó de 0,05955 a 0,01479. Una salida siempre nula daría errores de 0,10555 y 0,10238 en esos mismos subconjuntos.

Después se usaron los videos dorsales para introducir en copias del mismo cuadro un estímulo conocido de 0,040 en log verde/rojo lineal y de 0,008 en log azul/rojo. Se registra la mediana de la diferencia de cada rama frente a su propio cuadro sin estímulo. El cambio local alcanza un radio de la zona de medida y se desvanece a 1,48 radios. El amplio alcanza 2,9 radios y se desvanece a 3,8. El uniforme ocupa todo el recorte. Estas máscaras están fijas en la imagen y son estímulos de prueba. El control de deriva de cámara multiplica la luz total, incluido el brillo especular, por la misma relación cromática sin cambiar el tejido. El testigo lejano desplaza la retícula proximal 2,4 radios hacia la base del dedo. La opción sin referencia conserva la corrección espectral y presupone estabilidad de iluminación y cámara.

| Estímulo | Esperado | Color simple | Testigo proximal | Testigo lejano | Sin referencia |
|---|---:|---:|---:|---:|---:|
| Local | 0,040 | 0,0386 | 0,0373 | 0,0374 | 0,0371 |
| Amplio | 0,040 | 0,0387 | 0,0011 | 0,0376 | 0,0376 |
| Uniforme | 0,040 | 0,0387 | 0,0011 | 0,0004 | 0,0376 |
| Solo deriva de cámara | 0 | 0,0387 | 0,0011 | 0,0004 | 0,0376 |
| Local y reflejo | 0,040 | 0,0307 | 0,0292 | 0,0295 | 0,0294 |
| Amplio y reflejo | 0,040 | 0,0310 | −0,0017 | 0,0296 | 0,0297 |
| Uniforme y reflejo | 0,040 | 0,0310 | −0,0017 | −0,0025 | 0,0297 |
| Deriva de cámara y reflejo | 0 | 0,0391 | 0,0027 | 0,0009 | 0,0339 |

Hubo 108 pares legibles por condición sin reflejo y 104 con reflejo. En los 108 cuadros sin brillo añadido se comprobó que aplicar ese cambio uniforme antes o después del modelo de luz producía píxeles idénticos. La imagen, por sí sola, no puede separar esas dos explicaciones en este montaje. Al añadir un reflejo, el orden de las operaciones sí cambia el resultado. Tampoco se deduce de ello que un brillo de causa desconocida pueda servir de calibrador. El bloqueo real de la cámara del teléfono sigue pendiente de prueba.

**Próximo ensayo de captura.** Grabar la misma referencia de color inerte junto al dedo en toma directa con ajustes bloqueados y automáticos. Registrar exposición, ganancia, balance de blancos y sus posibles cambios por cuadro. Comparar la estabilidad de la referencia inerte frente a las dos zonas de piel. Repetir con iluminación cambiante y huellas de distintas extensiones. Evaluar en personas separadas qué amplitud se conserva, cuánta señal espuria aparece al cambiar la iluminante y qué errores de T90 resultan frente a marcas independientes. Mantener la abstención cuando falte evidencia para separar una recuperación amplia de una deriva de cámara. Un testigo más lejano también puede quedar dentro de la huella, salir del dedo o seguir otra superficie al girar.

## Auditoría y reproducción

La entrega contiene errores y diferencias numéricas. Las fotos, videos y posiciones individuales reales quedan en el equipo de origen. Desde esta carpeta, Python con NumPy permite repetir ambas auditorías.

```sh
python3 -B auditar238.py
python3 -B control238.py
```

En Datos.npz los ejes de scores son persona, codificación, tiempo, detención, reflejo, registro e indicador. Los cuatro indicadores son error posicional mediano y máximo, color simple y color corregido. Un valor ausente indica abstención. truth contiene el contraste ideal por persona, instante y rama de recuperación. swap registra las admisiones tras cambiar el dedo. video contiene diferencias, en el orden de desplazamiento horizontal y vertical del centro, color simple y corregido. En Contraste.npz los ejes de delta son video, instante, reflejo, tipo de estímulo y método en el orden de la tabla. La auditoría contrasta el sello de los métodos con los archivos y reproduce las estadísticas desde estas matrices.

Para generar de nuevo las observaciones hace falta el repositorio con OpenCV, NumPy y FFmpeg, los recortes de desarrollo de Fidelidad64 y el inventario local de 156 en el orden usado por fuentes230.py. Ejecutar en una copia de investigación desde la raíz del repositorio. Los dos comandos de exportación regeneran los resultados locales.

```sh
P="$PWD/build/r63/verificar/.venv/bin/python"
W="$PWD/build/ciclos234/tejido"
mkdir -p "$W"
cd Research/Ciclos234
. ./entorno.sh
cd tejido
export PYTHONPATH="$PWD:$PWD/../../Ciclos228/tejido:$PWD/../../Ciclos222/registro:$PYTHONPATH"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
"$P" -B -W error pruebas235.py
"$P" -B -W error pruebas238.py
for parte in piloto prueba video
do
  "$P" -B -W error medir238.py "$W/$parte.npz" --set "$parte"
done
"$P" -B -W error auditar238.py --exportar "$W"
"$P" -B -W error contraste238.py Contraste.npz
"$P" -B -W error control238.py --exportar
```
