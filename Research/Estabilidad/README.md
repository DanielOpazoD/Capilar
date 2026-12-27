# Capilar 2.1.6 · Meseta y comparación del T90

**Decisión de producto.** El tiempo de referencia sigue siendo el primer cruce interpolado del 90 % de recuperación visible desde la retirada. El ajuste con asíntota libre se informa por separado. La interfaz distingue el instante de vídeo de la duración. Se preservan el dedo seleccionado, los cuatro cuadrantes y el tramo oculto. Una meseta y un cruce no garantizan un tiempo preciso.

[Resultados y comparación](Resultados.md) · [Plan y decisiones de las tres iteraciones](Plan.md) · [Laboratorio de señal](resultados/laboratorio.csv)

## Qué mide cada método

- **Cruce.** El primer movimiento de salida fija el cero. Se toma el pico visible como amplitud inicial y se estima el color final en los últimos 0,38 s. Sobre la mediana de cuatro sectores se aplica el ajuste isotónico histórico. Se interpolan el 50, 63, 80 y 90 % con las marcas reales de tiempo. Los primeros tres se guardan solo en el CSV. No se atribuyen colores a la región oculta.
- **Ajuste experimental.** Desde el pico hasta el último cuadro útil se ajusta la señal residual normalizada con la función `B + A · exp(−ln(10) · (t/T)^p)`. El origen temporal es la retirada. La amplitud A y la asíntota B son libres. T corresponde al T90 del modelo completo. Esta interpretación supone una forma de la curva también para el inicio oculto. El método no conoce la presión ni reconstruye imágenes. Un ajuste robusto por proyección variable utiliza dos inicializaciones. Se descartan soluciones mal condicionadas, con parámetros en los límites, escasa caída visible, errores altos o divergencia entre inicializaciones. Si no hay apoyo suficiente, queda vacío.
- **Meseta.** La pendiente lineal de la cola en los últimos `max(1 s, 0,5 × T90)` se expresa en fracciones de la amplitud visible por segundo. Un valor absoluto superior a 0,025 o una diferencia absoluta entre la asíntota y la mediana final superior a 0,03 de la amplitud ajustada genera el aviso «Meseta no alcanzada». Si falta evidencia, se informa «Meseta sin confirmar». El inicio de la meseta es la primera muestra tras la última salida de una banda de 3,6 a 6,5 % en torno a la mediana final que se mantiene al menos 0,36 s. Se exige poco ruido y estabilidad del cruce al retirar los últimos 0,18, 0,36 y 0,54 s de las señales ya proyectadas. Al menos dos recortes deben ser evaluables.
- **Duración de seguimiento.** Para confirmar se exige observar hasta tres veces el mayor T90 de ambos métodos o completar la duración de la guía, lo primero que se cumpla. Para este control, 10 s tras soltar pasan a 15 s si el mayor T90 alcanza los 5 s. Se tolera un cuadro al final. Esta es una regla experimental de presentación. El vídeo completo sigue limitado a 40 s.
- **Reposo.** Se comprueba el mismo pulpejo mediante el contorno y la mediana de 100 × ln(G/R). Se excluyen los 0,15 s previos a la oclusión y se exigen al menos cuatro cuadros emparejados. Si la diferencia con el final supera el 15 % de la amplitud central, no se confirma la meseta. Sin reposo comparable el campo queda vacío. El reposo no fija la referencia final ni reduce el seguimiento.
- **Presentación.** Una cifra puntual requiere meseta confirmada, acuerdo entre los dos tiempos dentro de la mitad de `max(0,15 s, 5 % del cruce)` y una desviación del percentil 90 del remuestreo dentro de ese margen. Esta regla se ensayó en el laboratorio. No garantiza ese error en nuevos vídeos. Los botones de revisión llevan a cuadros reales. El cruce bruto y la comparación ciega permanecen en la exportación para auditoría.

## Incertidumbre

Se generan 64 réplicas deterministas con bloques de residuos de unos 0,16 s. Cada bloque usa los mismos índices para las cuatro zonas. El ajuste usa residuos respecto de su propia curva. El origen varía entre el cuadro previo y el primer movimiento detectado. Se comprueba la sensibilidad al excluir cada zona, al recortar la cola y al inicio oculto. Se incluye el desacuerdo con el ajuste para el cruce T90. Un suelo de incertidumbre depende del intervalo de muestreo y la duración. La deriva y un error de identificación del dedo pueden afectar a las cuatro zonas a la vez.

La escala de cada intervalo se fijó con la [serie 7](resultados/calibracion.csv). Para cada escena se tomó el peor error normalizado de sus variantes con lectura ordinaria. Se usó la posición `ceil(0,90 × (n+1))` de los máximos ordenados. Las escalas de los cuatro cruces y del ajuste se fijaron por separado. La calibración solo describe el simulador y está condicionada a que el método haya producido una lectura. No es una probabilidad individual ni una garantía clínica. Tampoco cubre necesariamente una curva de otra familia, un brillo o una liberación detectada en el cuadro equivocado.

**Por qué no se muestra ≥.** Con dos componentes de recuperación, el intervalo del clip corto puede excluir el cruce del largo. Además, el tiempo del último cuadro puede superar el T90 verdadero. Ni el cruce, ni el ajuste, ni el extremo inferior del intervalo son cotas físicas verificadas. Se conserva el aviso, se identifican los rangos como técnicos y se ofrece la estimación experimental en Cálculo cuando es identificable.

## Segunda referencia

Tras un rechazo temporal en un candidato único se permite una sola reevaluación con una ventana de 0,76 s. Ciertos vetos de color admiten esta reevaluación solo con reposo inicial. Se mantienen las comprobaciones anatómicas y ópticas. Las alternativas requieren concordancia de cuadrantes, un ajuste identificable cercano al cruce y una meseta estable o una comprobación adicional con reposo y asíntota concordantes. Siempre se muestran como intervalos. Todo control con intervalo se cuenta como falso positivo. No se modificaron los pesos de la red anatómica.

## Exportación

El CSV de pulpejo contiene 67 columnas. Las posiciones 1 a 36 se conservan. Los segundos de duración se cuentan desde la retirada. Los segundos de posición pertenecen a la línea de tiempo del vídeo.

| Campos | Significado |
|---|---|
| `desde_retirada_s`, `t90_visible_s` | Cruce desde la retirada y duración desde el pico visible. |
| `meseta_estado`, `meseta_desde_video_s`, `meseta_desde_retirada_s` | Estado, posición del primer cuadro de meseta confirmada y tiempo relativo. Las dos marcas quedan vacías si falta confirmación. |
| `t90_presentacion`, `t90_min_s`, `t90_max_s` | Cifra e intervalo o solo intervalo. Los extremos son técnicos. |
| `t90_ajuste_s`, `ajuste_min_s`, `ajuste_max_s`, `ajuste_menos_cruce_s` | T90 del modelo, extremos y diferencia respecto del cruce. |
| `ajuste_forma`, `ajuste_rms` | Exponente y raíz del error cuadrático medio normalizado. |
| `pendiente_fraccion_s`, `asintota_menos_final_fraccion`, `reposo_menos_final_fraccion` | Pendiente residual por segundo y diferencias de color normalizadas con signo. |
| `incertidumbre_inicio_s`, `recortes`, `sensibilidad_recorte_s` | Duración del cuadro anterior, recortes evaluables y máximo adelanto al recortar. |
| `remuestreos_cruce`, `remuestreos_ajuste`, `ventana_final_s`, `segunda_referencia` | Réplicas útiles, ventana de referencia y señal de segundo intento. |
| `t50_s`, `t63_s`, `t80_s` y sus sufijos `_min_s`, `_max_s` | Tiempos de cruce adicionales e intervalos correspondientes. |

La lectura ciega añade los mismos 31 campos para pulpejo. En una abstención no se rellenan tiempos automáticos. Los métodos anteriores conservan sus propios formatos.

## Reproducir

En macOS con Swift, FFmpeg, Python 3, NumPy y OpenCV, desde un clon con el historial que incluye 88ca7d2 y una carpeta de ensayos nueva, ejecutar los siguientes comandos.

~~~bash
./signal-test.sh
./pulpejo-test.sh
./Research/Estabilidad/laboratorio.sh
./Research/Estabilidad/lotes.sh
./Research/Estabilidad/ensayar.sh
python3 Research/Estabilidad/informe.py build/estabilidad/informe.html
~~~

Los ensayos generan vídeos locales en `build/estabilidad`. El motor solo recibe sus rutas. Las etiquetas se leen después de calcular las predicciones. El informe interactivo se genera con los CSV publicados de esta versión. Las diferencias de decodificador, sistema operativo y bibliotecas pueden cambiar los resultados. Ningún vídeo personal se distribuye con los ensayos.
