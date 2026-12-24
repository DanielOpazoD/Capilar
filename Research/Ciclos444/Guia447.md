# Capilar 447 · Prueba personal de percepción

## Antes de participar

Abre [Piloto447.html](Piloto447.html) en Chrome. Reserva unos ocho minutos, usa un brillo constante y evita otras ventanas durante las tomas. La prueba funciona sin conexión. Guarda la primera ronda antes de repetirla.

1. Observa el pulpejo presionado. Cuenta desde que el operador empieza a retirar el dedo hasta que te parezca que el color ha vuelto. Mantén la atención en el mismo sitio.
2. Puedes contar mentalmente e ingresar solo los segundos. Para estudiar en qué momento percibiste el final, activa el cronómetro y pulsa una vez al comenzar y otra al terminar. Si ajustas la cifra después, el archivo conservará también las marcas originales. Usa el mismo método durante la ronda si te resulta cómodo.
3. También puedes indicar «No volvió el color», «No vi palidez» o «Tengo dudas». Evita adivinar. Puedes volver a ver una toma y quedará registrado el número de reproducciones.
4. Completa la primera serie, descansa y continúa con la segunda. Al terminar, pulsa **Descargar CSV**. Las respuestas quedan en la memoria de la pestaña. Cerrar, recargar o reiniciar borra la ronda. El programa no envía datos. Guarda el CSV de forma privada.

Para mantener el cegamiento, lee lo que sigue después de la prueba.

## Diseño y análisis

El piloto estudia la percepción individual en videos sintéticos. Oculta las referencias en la interfaz hasta completar las 20 presentaciones. El HTML incorpora las etiquetas para funcionar sin conexión y permite inspeccionarlas si se abre el código. No hay predicciones del modelo en la selección ni en la presentación.

**Serie A** contiene doce manos de desarrollo sin cambio programado del vecino. Hay ocho llegadas al T90, dos retornos parciales con techo de 70 y 89,5 % y dos controles sin blanqueamiento del objetivo. Se repite una llegada y un retorno parcial, sin avisar y con al menos cuatro tomas intermedias. La primera presentación aporta al análisis principal. Las otras dos miden repetibilidad y quedan fuera del denominador principal.

**Serie B** contiene seis variantes de las manos previas. El vecino cambia de color con un reloj propio. Para cada par se conservan la curva del objetivo, la retirada y las condiciones de cámara e iluminación. Incluye una llegada por banda, un retorno parcial y un caso sin blanqueamiento del objetivo. El orden se mezcla dentro de cada serie. Presentar B siempre al final protege A de la exposición previa al distractor. La familiaridad, el cansancio y la práctica limitan cualquier atribución causal al vecino.

El generador utiliza únicamente las 24 manos de desarrollo. Descarta las manos de cualquier MP4 duplicado. En este banco, dos etiquetas distintas produjeron el mismo video con vecino en la mano 31013007. Las bandas de T90 son 1,5 a menos de 6, 6 a menos de 7, 7 a menos de 8 y 8 a 8,5 segundos. En cada banda se eligen dos manos con contrastes distintos y se minimiza el desequilibrio de guantes, forma, luz, movimiento y compresión. En la primera banda se elige un T90 inferior a tres segundos y otro superior o igual a tres. Los dos tipos de control también incluyen ambos contrastes. El muestreo deliberado y el pequeño número de manos impiden estimar prevalencias o rendimiento clínico.

El indicador de aciertos usa una diferencia absoluta estrictamente inferior a 0,5 s entre la respuesta y el T90. El denominador incluye las ocho llegadas. La media usa solo las cifras disponibles y muestra su cantidad. Las cifras en nulos y en retornos parciales se informan por separado. El explorador compara el tiempo introducido con los primeros cruces de 60 a 95 % cada 0,5 puntos sobre las ocho llegadas, e indica cuántas alcanzaron el corte y cuántos controles parciales lo cruzaron. Una cifra al 88,5 % en una curva detenida al 89,5 % no implica llegada al T90. Elegir un corte en esta misma sesión solo genera una hipótesis que requiere otra muestra.

## Datos de la prueba

El CSV usa UTF-8 con BOM, separador de punto y coma y coma decimal. Las primeras doce columnas conservan el formato de 441. Cada fila representa una presentación.

- `grupo` identifica principal, repetición o vecino. `serie_toma` localiza la fila en pantalla. `par` vincula la escena original y su versión con distractor. `toma_original` identifica la primera presentación.
- `estimacion_s` conserva la respuesta final. `inicio_reloj_s` y `fin_reloj_s` son marcas del archivo de video. `fin_menos_retirada_s` separa la percepción final del error al iniciar la cuenta. `ajuste_al_reloj_s` muestra la corrección respecto de la duración visualizada con dos decimales.
- `fraccion_al_detener` usa el último cuadro simulado alcanzado por la marca final a 30 fps. El campo queda vacío sin marca, antes de la retirada, en controles nulos o fuera de la curva. La fracción programada se distingue de la percepción del color y del volumen sanguíneo. La latencia de respuesta y la sincronización de pantalla limitan la interpretación.
- `intentos_json` conserva modalidad, inicio, fin y finalización de las reproducciones, incluidas las interrumpidas tras iniciarse. Usa el formato numérico propio de JSON. Las columnas simples de reloj corresponden a la última reproducción. Una modalidad visible sin pulsaciones completas no identifica el instante del final percibido.
- Las 71 columnas finales conservan los tiempos de cruce. Las celdas vacías reflejan ausencia de cruce o de referencia. Un cambio en el explorador no altera el CSV.

## Reproducción técnica

Desde esta carpeta, las pruebas del archivo portátil requieren Python 3. La reconstrucción usa además los MP4 y metadatos de desarrollo de 444. La prueba de navegador requiere Node, Playwright y Chrome instalados.

```sh
python3 -B -m unittest pruebasPiloto447
python3 -B piloto447.py --output /tmp/Piloto447-reconstruido.html
cmp Piloto447.html /tmp/Piloto447-reconstruido.html
node testPiloto447.cjs
```

La prueba automatizada abre el archivo local, inicia la reproducción real y adelanta cada toma solo dentro del test. Comprueba el recorrido de ambas series, las cuatro clases de respuesta, correcciones, repeticiones, exportación y reinicio. Comprueba también que no se soliciten recursos externos y que la página quepa en anchos de 320, 390 y 1200 píxeles. Los datos automáticos son ficticios. El archivo se verificó con Chrome de escritorio sin interfaz gráfica, con ventanas de distintos tamaños. Safari y un iPhone físico quedan pendientes de verificación.
