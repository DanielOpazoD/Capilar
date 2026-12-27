# Laboratorio de densidad y centro

## Cómo usar la entrega

- **Centro.html** compara tres posiciones de presión manteniendo la mano. El círculo blanco es el centro programado, la cruz verde es el centro estimado en el seguimiento y el rombo naranja es la propuesta retrospectiva. El control de área muestra la extensión del rectángulo de muestreo. Las marcas iniciales y los errores se calculan con la trayectoria registrada más próxima al fotograma mostrado.
- **Explorar.html** muestra ocho tomas y las 15 combinaciones de puntos y cadencia. Los dos visores funcionan sin conexión y llevan incorporados los videos simulados.
- **Medir-50.command** permite elegir un archivo en este Mac. Es una entrada de investigación al lector 50 con el centro habitual. Recorta una copia temporal en el cuadro de emisión, vuelve a leerla y se abstiene si el cierre o los tiempos no se reproducen. No instala nada en el teléfono ni sustituye la aplicación de Mac. La ruta con argumento se probó en cuatro videos sintéticos. El selector de archivo y el diálogo de macOS se comprobaron por compilación. No se han comprobado aquí grabaciones clínicas.
- **Mallas.csv** contiene las decisiones de 49 y 50 en los 1.152 casos. Los campos de las sondas solo se completan para positivos con mapa. **Centros.csv** contiene 1.008 escenarios del primer examen con blanqueamiento y 576 de la intervención. No se deben sumar como una sola población de tiempos.

## Qué se compara

Las mallas son subconjuntos de una misma cuadrícula de 33 × 33. Cada lectura interpola el color en el video original. El seguimiento se estima por separado en un mapa de 90 × 160. Una posición adicional puede corresponder al mismo píxel físico que otra. La trayectoria se interpola solo entre observaciones de seguimiento con apoyo. Se emplean dos bloques de falange para la referencia de iluminación. El muestreo de 31 tiempos usa el cuadro más próximo, el de 91 usa tres observaciones próximas por tramo y la variante completa aprovecha los cuadros admitidos dentro de cada intervalo. Finalmente se mantiene el mismo número de entradas en todas las sondas.

La sonda de 5 × 5 en este ensayo lee puntos de la misma manera que las demás. El lector 49 promedia parches y tiene otras ramas. Por ello el error de la sonda de 25 puntos no representa el error de Capilar 49. Las 15 sondas no son independientes. Los errores de un seguimiento equivocado o del color común pueden afectar a todas a la vez. Los intervalos del estudio de mallas son comparaciones por mano sin corrección por multiplicidad.

El campo de blanqueamiento simulado se define en la superficie visible del dedo. Para la intervención lateral se mueve su centro, junto con el dedo del operador, en el eje local de la falange. En el estudio diagnóstico se compara la posición estimada con la proyección del centro programado, descontando la traslación simulada en los instantes evaluables. La distancia pequeña como fracción del radio es un criterio experimental. Nunca se utiliza la verdad del generador para ajustar una lectura. No se pretende estimar el centro de fuerzas físicas a partir de una sola imagen.

El localizador por color se calcula en una ventana de 41 × 41 posiciones que puede extenderse fuera del rectángulo de medición. Busca cambio cromático sostenido respecto a la falange, excluye saturación y zonas con tono inestable, reduce el peso de las grandes variaciones del rojo y calcula un centro ponderado en cada uno de tres contrastes temporales. Exige dos apoyos. Los datos hasta 9,6 s sirven para describir el centro retrospectivamente. La evaluación frente al centro programado se mantiene en archivos distintos del reloj. Los ejemplos del visor lateral muestran un trío próximo a la mediana, otro con tres dedos y guante y otro con respuesta lateral reducida.

## Cómo reproducirlo

Desde `Research/Densidad50`, usar la instalación local de Python, FFmpeg y los [artefactos de Capilar 49](../Optica49/Metodo.md). Los pesos de las 15 sondas se colocan en `build/r50` y se comprueban con `pesos.sha256`. El paquete incluye el código y los pesos de esta ronda, con dependencia del proyecto local y sus modelos anteriores. Los lectores reciben un video a la vez. El siguiente comando usa la versión con comprobación de emisión.

```sh
./Medir-50.command /ruta/al/video.mp4
```

Para repetir la evaluación con los pesos fijados se necesitan los bancos de 49, incluido el de detalle y la réplica de compresión.

```sh
source ./entorno.sh
set -e
shasum -a 256 -c codigo.sha256
"$PYTHON" banco50.py
"$PYTHON" extraer50.py piloto sensor replica
"$PYTHON" preparar50.py piloto sensor replica
"$PYTHON" examen50.py --leer
for paso in resumen50 ablacion50 referencias50 centro50
do
  "$PYTHON" "${paso}.py"
done
"$PYTHON" sitio50.py principal desplazado
for paso in centro_optico50 contraste_centro50 panel50 mostrar_centro50 verificar50
do
  "$PYTHON" "${paso}.py"
done
export O="$PWD/../../../outputs/Capilar-50" Z="$work"
NODE_PATH="$base/r46/check/node_modules" node panel50.cjs
NODE_PATH="$base/r46/check/node_modules" node centro50.cjs
```

Para reentrenar se utiliza `"$PYTHON" entrenar50.py` después de preparar los tres bancos de desarrollo en una copia separada. Regenera pesos y el índice de huellas. El examen fijado exige las huellas publicadas. La recopilación local verificó las 1.728 huellas digitales distintas en las dos pruebas nuevas de 50 y la separación por mano. La prueba de navegador utilizó Chrome y playwright-core sin red.
