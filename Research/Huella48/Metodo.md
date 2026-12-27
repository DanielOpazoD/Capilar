# Qué puede reconocer Capilar en diez segundos

Se estudia la recuperación del **contraste de color de la zona del pulpejo comprimida**. El movimiento inicial de retirada del operador define el cero. La liberación de la presión y la primera imagen con el contacto despejado pueden suceder en momentos diferentes. El estimador conserva ese intervalo en el reloj y reconoce que su señal óptica inicial es incompleta. El T90 técnico se refiere al 90 % de recuperación del contraste. No mide directamente caudal, oxigenación, volumen sanguíneo ni pronóstico. La utilidad clínica de ese corte y del horizonte de diez segundos queda por estudiar.

## Seis preguntas para cada video

| Capacidad | Lo que calcula el lector | Qué podría invalidarla |
|---|---|---|
| Identidad anatómica | Reutiliza el anclaje de 44 y sigue el contacto en coordenadas del dedo. Mantiene 25 parches de contacto, 25 de punta y 36 de referencia. | Un deslizamiento al dedo vecino, un cambio de pose o una región tapada. La auditoría coteja los centros con la geometría simulada en cada muestra. |
| Identidad óptica | Compara el contraste 100 × [log(R/B) + 0,45 × log(R/G)] con la falange. Examina por separado el cambio logarítmico del rojo, los recortes de señal y la inestabilidad de cada parche. | Un reflejo con tinte y un ajuste de la cámara pueden alterar tanto el brillo como el color. Es una separación parcial de señales en video comprimido. |
| Identidad espacial | Mide el centro del cambio, diferencias entre lados y entre centro y borde. Proyecta cada mapa en la forma espacial obtenida de la parte visible y conserva los residuos. Un bosque aparte estima tres componentes de dirección. | Una trayectoria de luz puede imitar una progresión local. Se prueban gradientes opuestos a igual recuperación media y cambios de luz a gradiente fijo. |
| Identidad temporal | Describe pendientes, cambios de pendiente, pausas, reanudaciones y variación de la cola. Combina relojes locales y dos referencias mediante árboles extremadamente aleatorizados. | Dos secuencias todavía idénticas pueden tener finales opuestos. Un pronóstico tampoco prueba que ya ocurrió el cruce. |
| Incertidumbre | Separa la dispersión entre árboles, la sensibilidad a retirar regiones y el permiso de emitir una cifra. La banda nueva usa el percentil 90 de errores absolutos de desarrollo entre las propuestas aceptadas. | Los árboles comparten datos y la calibración se usó para elegir el diseño. Es una banda descriptiva, sin garantía de cobertura individual. |
| Observabilidad | Pregunta si se vio suficiente tejido con continuidad. Registra el primer tiempo utilizable, el mayor hueco, el número de puntos fiables y efectivos, la estabilidad al retirar zonas y la coherencia con una misma forma espacial. | Lo tapado durante la retirada no se observa retrospectivamente. Si la referencia previa es incierta y varias trayectorias explican el mismo color final, la regla puede abstenerse. |

El motor previo conserva su primer cierre dentro de la ventana. Solo se corrige el adelanto del reloj rápido en 0,15 s, sin sobrepasar el instante de emisión. La revisión adicional usa un único punto de decisión desde 9,8 s. Una ganancia de cobertura tardía tiene un coste de espera que se contabiliza por separado. Una abstención no equivale a un T90 mayor de diez segundos.

Las curvas auxiliares se normalizan provisionalmente con los dos últimos bloques visibles. Sus cruces relativos son entradas al estimador y pueden estar sesgados en registros truncados. Ni esa meseta provisional ni la mera duración del video confirman un T90. La primera imagen de reposo solo participa en el permiso de dar una nueva cifra. La predicción temporal y la orientación se calculan sin ese color previo.

## Qué se puso a prueba

- **Neon** propuso estudiar qué parte del fenómeno resulta observable, perturbar el reposo, suavizar las detenciones y variar la exposición. Se implementaron esas pruebas y una ponderación continua de parches. Queda pendiente una medición física de la oclusión y de la respuesta radiométrica de cada cámara.
- **Fable 5.2** propuso comprobar si la huella inicial se apaga sobre el mismo tejido, variar únicamente el ritmo de la recuperación y exigir 600 detenciones independientes al 89 %. Se implementaron la descomposición en forma y residuo, las parejas con cambios de duración y el desafío independiente. Una única forma fija puede fallar si las regiones se recuperan con retrasos distintos. Se conserva el residuo para estudiarlo.
- **Astra** separó el estimador de dirección del permiso de confirmar. Su acierto en la tarea de orientación se mide aparte. El reloj aprovecha diferencias espaciales, pero la etiqueta de dirección del generador y el resultado del clasificador de dirección no pueden autorizar el cierre. La comparación global elimina los descriptores de distribución y su prueba de apoyo. Sigue usando zonas anatómicas. No permite aislar el efecto de una sola variable.

## Prueba de identificabilidad

Si una señal de déficit sigue la forma 0,11 + 0,89 × d(t), su cambio desde el inicio tiene la misma forma que una recuperación completa de amplitud 0,89. En una observación escalar, con origen y amplitud desconocidos, ambas explicaciones pueden producir la misma secuencia. La información espacial, un control de reposo independiente y la calidad de la adquisición pueden ayudar. Ningún modelo puede distinguir dos prefijos idénticos hasta que exista evidencia diferente.

Para comprobarlo se sustituye únicamente en la segunda oportunidad el reposo por la mediana de las últimas ocho muestras disponibles, manteniendo el video posterior a la retirada intacto. La prueba verifica que los descriptores de fecha son idénticos. Si suben los falsos positivos, queda demostrado que el control aporta información en ese simulador. No establece cuál sería el efecto de modificar la iluminación previa en una mano real.

## Repetición local

Usar el entorno científico del proyecto y los artefactos previos de 32 a 47, incluidas las dos series cortas de 47. Se requieren FFmpeg, NumPy, SciPy, scikit-learn, PyTorch y OpenCV. Las órdenes se ejecutan desde Research/Huella48. Las semillas y rutas están en el código. El entrenamiento y el examen completo pueden tardar varios minutos y escribir varios GB. Guardar una copia de los pesos fijados antes de regenerarlos con otra plataforma.

```sh
source ./entorno.sh
shasum -a 256 -c codigo.sha256
for paso in banco frentes suave apoyo contraste muestreo entrenar
do
  "$PYTHON" "${paso}48.py" || break
done
for paso in examen auditar anatomia resumen pruebas
do
  "$PYTHON" "${paso}48.py" || break
done
```

El lector individual se ejecuta con `"$PYTHON" analizar48.py archivo.mp4`. Se requiere el archivo de parámetros modelo48.npz en build/r48 y los motores anteriores. Si se usa el paquete local, copiar el archivo de parámetros incluido en vez de entrenar. La comprobación rechaza un archivo de parámetros distinto del fijado. El visor se abre localmente con su carpeta clips al lado. Para sus pruebas se utilizan Node, playwright-core y Chrome con las variables Y y U apuntando a la entrega y al directorio de trabajo.

Los mapas y los tiempos programados que aparecen en el visor son retrospectivos. Las escenas se eligieron para ilustrar errores y aciertos. La evaluación cuantitativa incluye las manos sin seguimiento y todas las abstenciones.

Para regenerar los controles posteriores y la réplica con 48B, manteniendo intacta la salida de 48, se agregan estos pasos después de la secuencia anterior.

```sh
shasum -a 256 -c revision.sha256
for paso in limites48 retrospectivo48 replica48 examenB48 luz48 comprobarB48 panel48
do
  "$PYTHON" "${paso}.py" || break
done
```

El visor necesita tanto los videos iniciales como los de esta réplica. El lector de la variante B se llama con `"$PYTHON" analizarB48.py archivo.mp4`. El archivo Replica48B.csv contiene los cuatro brazos comparados. La columna de prefijo nuevo verificado se rellena cuando la vía adicional de 48B dio una cifra. Se conserva en blanco cuando no se utilizó esa vía.

Las 460 manos con mapas de entrenamiento del estimador de tiempo y del veto aportaron 1.783 registros utilizables. Solo se entrenó el reloj con cruces programados. El modelo de orientación recibió 181 mapas de las variantes con gradiente directo e inverso. Se utilizaron 1.189 mapas para las comparaciones de desarrollo del reloj y los controles. La banda de las nuevas cifras de 48 tiene semiancho de 1,70 s. En 48B se conserva como referencia descriptiva de 48. El cambio en la selección impide trasladar una garantía de cobertura a 48B. La única información asociada a etiquetas del generador utilizada para puntuar el lector se incorpora tras calcular su propuesta. Las etiquetas de entrenamiento se usaron antes, en manos diferentes.

Si se vuelve a generar el paquete de entrega, primero se comprueba el visor con `node panel48.cjs`, con Chrome, playwright-core y las variables Y y U configuradas. Luego se ejecuta `"$PYTHON" entrega48.py`. El ZIP reúne los clips del visor, tres CSV, los documentos, resultados, código de la ronda y parámetros adicionales. Las dependencias de investigación anteriores permanecen en el proyecto local.

## Último examen y motor conservador

El último paso es repetir la comparación completa en otra población de 840 manos. Desde el mismo directorio se comprueba el sello y se ejecutan los dos programas.

```sh
shasum -a 256 -c final.sha256
"$PYTHON" bancoC48.py
"$PYTHON" examenC48.py
```

La ejecución normal de `"$PYTHON" lector48.py archivo.mp4` utiliza **48T**. Esta variante mantiene las decisiones de 47 dentro de la ventana y corrige el reloj rápido. La opción `--motor 48C` evalúa además la vía espacial con el control de sensibilidad al reposo. En el CSV Final48C.csv se comparan los cinco brazos. En esa prueba se vuelve a ejecutar sobre un MP4 cortado cada cifra adicional de 48C y se exige coincidencia con la lectura del archivo original. Una segunda comprobación quita el reposo y una tercera modifica las muestras posteriores. El modelo no requiere etiquetas del generador para analizar un archivo nuevo.

Para generar la entrega con las tres series completas, utilizar panel48.py, la prueba del visor y entrega48.py después del último examen. La entrega conserva la versión de solo reloj como opción predeterminada del lector. Los parámetros son adicionales a los modelos previos del repositorio.

La auditoría `"$PYTHON" integridad48.py` cruza las tres series de CSV, los recuentos publicados, los identificadores y los resúmenes SHA-256 de los MP4. Ejecutarla después de examenC48.py y antes de entrega48.py. Las agrupaciones por mano mantienen juntas las tomas que comparten una escena.
