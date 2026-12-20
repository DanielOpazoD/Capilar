# Capilar 112 · Qué se puede comparar con grabaciones reales

La pregunta es si el movimiento del dedo y los cambios de color de una toma real se parecen a los que genera el simulador durante el mismo segundo. Aquí se mide la distancia entre perfiles ópticos. No hay tiempos reales independientes para calcular exactitud, cobertura o falsos positivos clínicos.

## Material disponible y procedencia

* La [demostración 1 de I‑MICRO](https://link.springer.com/article/10.1186/s13063-020-04549-y#MOESM1), Legrand y colaboradores, *Trials* (2020), se empleó para explicar el procedimiento a los investigadores. Se analizó una copia local del [suplemento alojado por PMC](https://pmc-oa-opendata.s3.amazonaws.com/PMC7329442.1/13063_2020_4549_MOESM1_ESM.mp4), bajo la [licencia CC BY 4.0 del artículo](https://creativecommons.org/licenses/by/4.0/). Los cálculos y las anotaciones geométricas son propios. La escena dura 18 s a 30 fps y contiene varios dedos, guantes y compresión del pulpejo mediante una lámina transparente, con un contador de 10 s superpuesto. Hay reflejos durante la retirada. El contador es una guía de maniobra, no una anotación del T90. Los duplicados de este archivo se cuentan una vez. Estas imágenes ya eran conocidas por el proyecto.
* Para el ejemplo privado de presión directa se reutilizó exclusivamente en local la anotación de [Observación 78](../../Observacion78/Realismo.md). La toma comienza con el operador comprimiendo. Carece de reposo descubierto y de una medición independiente. Se excluye del archivo público de resultados. No se redistribuyen imágenes, trayectorias ni nombres de archivos personales.
* El [banco histórico](../../Ciclos96/simulador/README.md) aporta 240 manos de desarrollo de las series 96 a 100, con dos recuperaciones completas por mano. Los tiempos simulados de los índices 0 y 2 se generaron en 1,25–4 s y 4–9,5 s respectivamente. Los dos grupos comparten manos. La comparación excluye los demás índices, los exámenes nuevos y la reserva 2.1.5.

## Búsqueda dirigida de otras series

Búsqueda por metadatos el 20 de diciembre de 2026. Los recuentos indican coincidencias de búsqueda y pueden solaparse. No representan participantes. Se requirió que la licencia y procedencia permitieran el análisis, que se viera el pulpejo, que la retirada fuera localizable y que el protocolo se pudiera describir. Para puntuar el T90 se requeriría además una referencia independiente sincronizada. No encontré un banco nuevo que satisfaga todo lo anterior.

* [Europe PMC](https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=%28TITLE_ABS%3A%22capillary%20refill%22%20OR%20TITLE_ABS%3A%22capillary%20refilling%22%29%20AND%20%28BODY%3A%22video%22%20OR%20BODY%3A%22videos%22%29%20AND%20HAS_SUPPL%3Ay%20AND%20OPEN_ACCESS%3Ay&format=json) devolvió 24 artículos con suplementos. Se revisó el inventario de archivos de PMC y la descripción de materiales candidatos. Se descartaron ejemplos de [pie](https://pmc.ncbi.nlm.nih.gov/articles/PMC12476274/), [planta y tórax](https://pmc.ncbi.nlm.nih.gov/articles/PMC11661656/), [colgajos](https://pmc.ncbi.nlm.nih.gov/articles/PMC10873382/) y [veterinaria](https://pmc.ncbi.nlm.nih.gov/articles/PMC11046973/). El estudio de [Goette y colaboradores](https://pmc.ncbi.nlm.nih.gov/articles/PMC13809543/) describe el pulpejo y una lámina. El acceso a sus datos requiere solicitud. La disponibilidad para investigación y el permiso de reutilización para entrenar deben verificarse por separado.
* [GitHub](https://github.com/search?q=%22capillary+refill%22&type=repositories) devolvió 13 proyectos. Los cinco videos anotados de [Capillary Refill Time](https://github.com/YannS-source/Capillary-Refill-Time) usan uña y barra. El algoritmo publicado calcula el intervalo entre el 5 % y el 92 % de su señal. Incorporarlos como T90 de pulpejo introduciría un cambio simultáneo de anatomía, origen y final.
* Se examinaron títulos y tipos de registro en [Figshare](https://figshare.com/search?q=%22capillary%20refill%22) con «capillary refill» (124 coincidencias) y [DataCite](https://commons.datacite.org/doi.org?query=%22capillary%20refill%22) (32 con variantes de «capillary refill», «capillary refilling», «capillary reperfusion», «capillary filling time», «capillary blanching», «finger blanching» y «digital refill time», restringidas a conjuntos y audiovisuales). Fue un cribado dirigido, sin inspeccionar todos los adjuntos de cada registro.

## Método

Se comprobó la integridad de cada MP4 simulado por SHA‑256 y la correspondencia entre semilla, inicio, T90, clave y atlas de 13 posiciones. Para cada mano se reconstruyeron punta, eje y diámetro D a partir de la máscara del simulador. Se exige que, en el atlas de reposo, cada círculo de muestreo esté al menos en un 98 % sobre el dedo objetivo. La comparación conserva las manos con geometría admisible en ambos grupos. Se usa la pose del simulador únicamente al primer instante analizado. Las posiciones posteriores proceden de la correlación de imagen en verde de [Observación 78](../../Observacion78/realismo78.py). Este registro estima traslación y no demuestra identidad del tejido frente a torsión o deformación.

En I‑MICRO se marcó manualmente la primera retirada visible de la lámina cerca del cuadro 367 (índices desde cero, 12,23 s) y la lámina despeja el centro aproximadamente en el 374. La vista aporta unos 5,73 s desde la retirada hasta el último cuadro. La punta inicial se aproximó por (942, 252), el eje por (0,11, 1) normalizado y D por 80 px. En la toma directa se usaron los cuadros 54 para el inicio del movimiento y 57 para el pulpejo visible. Quedan unos 1,80 s de observación. Ninguno de estos orígenes procede de un sensor de fuerza.

Se leen 11 cuadros entre 0,50 y 1,50 s desde el movimiento, cada 0,10 s. Se promedia por área antes de remuestrear a 24 píxeles por D. El disco central tiene radio 0,22 D y centro a 0,58 D de la punta. La referencia proximal usa el mismo radio a 1,55 D. Se mide además cuánto varía esa referencia si se mueve a 1,37 D o 1,73 D. Los discos alternativos se solapan. El objetivo es evaluar sensibilidad a la posición, sin asumir que la falange sea un patrón óptico invariable.

Se define C = 100 ln((R+1)/(G+1)) por píxel de vídeo decodificado. Las unidades son arbitrarias. El cambio es la media de los tres últimos instantes menos la de los tres primeros. El diferencial resta el cambio proximal al central. La dispersión espacial es la desviación estándar de los cambios de cuatro cuadrantes. El movimiento indica el máximo desplazamiento de la plantilla dividido por D. El porcentaje de rojo ≥250 es la fracción de muestras cerca del techo digital, sin conocer si el sensor recortó la señal. Se informa tanto el promedio de esa fracción como su mediana temporal para distinguir dos agregaciones distintas.

En la demostración se desplazó el origen ±3 cuadros y la punta ±0,1 D en el eje. Son nueve perturbaciones incluyendo la nominal. No son nueve tomas independientes. En el ejemplo privado se alteró solo la punta. No se usaron resultados reales para ajustar el lector.

## Resultado óptico

Se verificaron 480 archivos. Faltó geometría válida para 11 manos en ambos grupos, quedaron 229 pares (458 clips) y no se excluyeron pares adicionales por máscara. Esa proporción describe el acceso al atlas durante la auditoría. No equivale a la cobertura del programa. En las columnas del simulador se indica la mediana y, entre paréntesis, los percentiles 10 y 90 de las manos. No se asignó la demostración a un grupo de velocidad.

| Magnitud | I‑MICRO | Simulación 1,25–4 s | Simulación 4–9,5 s |
|---|---:|---:|---:|
| Ancho nativo en píxeles | 80 | 44,3 (30,8 a 58,2) | 44,3 (30,8 a 58,2) |
| Desplazamiento máximo, % de D | 6,64 | 5,93 (2,05 a 12,98) | 5,50 (1,81 a 12,01) |
| Correlación mínima de la plantilla | 0,962 | 0,989 (0,966 a 0,995) | 0,993 (0,981 a 0,999) |
| Fracción media con rojo ≥250, % | 0,00 | 0,00 (0,00 a 0,00) | 0,00 (0,00 a 0,04) |
| Cambio de C en el centro | 6,49 | 5,19 (1,61 a 11,02) | 2,56 (−0,11 a 6,23) |
| Cambio de C en la referencia | −0,79 | −0,41 (−1,93 a 0,86) | −0,30 (−1,70 a 0,95) |
| Cambio diferencial | 7,28 | 5,83 (1,75 a 11,53) | 3,02 (0,14 a 7,29) |
| Dispersión entre cuadrantes | 0,88 | 1,06 (0,48 a 2,15) | 0,75 (0,31 a 1,62) |
| Rango al trasladar la referencia | **3,76** | **0,64 (0,20 a 1,80)** | **0,63 (0,19 a 1,47)** |

El movimiento de la demostración está cerca del centro de las dos distribuciones. La correlación de la plantilla es baja en comparación con ambas. Al desplazar la referencia, su variación supera el 96,1 % y el 99,6 % de las simulaciones respectivas, según la fracción histórica menor o igual al valor observado. Con las perturbaciones del origen y de la punta el rango cambia de 0,99 a 6,78, y el diferencial varía de 5,11 a 7,87. La evidencia de una referencia inestable depende de la localización y del instante elegido. Un pliegue, la iluminación de la lámina y la pérdida de registro siguen siendo explicaciones posibles.

El [lector histórico](../../Reposo69/reposo69.py) exige imagen vertical desde la decodificación. La demostración tiene contenedor horizontal de 1920 × 1080 con una región central vertical. Aun recortándola faltaría tiempo para la ventana de 9,9 s tras la retirada anotada. Estas mediciones ópticas emplean una inicialización manual independiente de ese lector. **Aquí no se calculó un T90 real.**

### Próxima prueba propuesta

En simulación independiente, mantener fijos la anatomía y el relleno y cambiar por separado la posición de un pliegue, la sombra del operador, el reflejo móvil y el recorte de cada canal. Comparar la sustracción de una sola referencia con el acuerdo entre varias referencias y con abstención si las referencias discrepan. Separar el efecto sobre el inicio, la lectura de color y la decisión de emitir un tiempo. Incluir controles sin cruce y conservar los denominadores de quienes pierden la medida. No fijar umbrales con las dos tomas conocidas.

## Reproducción

Desde la raíz del proyecto se necesitan los MP4 históricos, el entorno de Python del simulador y el suplemento local cuyo resumen SHA‑256 comprueba el script. Definir la variable IMICRO con la ruta al suplemento. El ejemplo privado es opcional y se mantiene fuera de la salida pública.

```sh
repo="$PWD"
python="$repo/build/r63/verificar/.venv/bin/python"
export PYTHONDONTWRITEBYTECODE=1
cd Research/Ciclos96/simulador
. ./entorno.sh
export PYTHONPATH="$repo/Research/Observacion78:$PWD:$PYTHONPATH"
cd "$repo"
mkdir -p build/ciclos108/real
"$python" Research/Ciclos108/real/pruebas112.py
"$python" Research/Ciclos108/real/real112.py --public "$IMICRO" >build/ciclos108/real/publico.json
```

[Resultados agregados de la simulación y del suplemento público](Resultados.json). Los percentiles son posiciones descriptivas con empates incluidos. Los extremos de las nueve perturbaciones se guardan en el primer y el último elemento de cada arreglo de sensibilidad. No son intervalos de confianza.
