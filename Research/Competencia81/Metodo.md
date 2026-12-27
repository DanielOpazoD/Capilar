# Qué ve y qué calcula Capilar 81

Se parte de una sola película. Se estima la retirada del dedo del operador y se registra el pulpejo frente a la imagen de reposo con el mismo localizador óptico de 80. Se conservan 13 zonas, una central, cuatro intermedias y ocho exteriores. Otras 8 muestras del anillo y 15 de la falange se promedian por separado. Esas dos referencias sirven para estimar la iluminación y el movimiento comunes. La cadena completa sigue siendo retrospectiva.

## Dos hipótesis en competencia

La red recibe un perfil de reposo y 38 ventanas centradas cada 0,25 s desde 0,50 hasta 9,75 s tras la retirada estimada. Para cada zona se calculan cambios RGB frente al reposo, restando el 70 % del cambio de la falange y el 30 % del anillo. Con esa corrección se pronostican el verde, la diferencia verde menos rojo y verde menos azul. Las ventanas se agregan en el tiempo. El centro de la ventana no es su hora de disponibilidad.

Una red compartida codifica la señal, su variación a dos escalas, la posición radial y la calidad de seguimiento. Un promedio ponderado y otro uniforme alimentan una GRU de 64 componentes. A partir de ese estado y la representación de cada zona, dos salidas pronostican tres contrastes para tres horizontes. En total hay 234 predicciones por ventana.

- La salida A aprende de recuperaciones que alcanzan T90. La salida B aprende de las detenciones, tanto suaves como bruscas. Ambas son regresiones condicionadas a la clase. No se impone matemáticamente que sus curvas crucen o se detengan.
- Cada pronóstico se compara con la observación cuando llega su plazo de 0,25, 0,75 o 1,50 s. La pérdida robusta es la media de `sqrt(1 + (error / 2.5)^2) − 1` entre zonas y contrastes. Una diferencia positiva entre el error de B y el de A favorece A. Los ceros de los plazos sin vencer no se usan para calcular la ventaja media del selector.
- El juez recibe el estado compartido, la diferencia por horizonte, su acumulado y el error medio. La diferencia se limita antes de acumularla. Se bloquea el gradiente directo del juez a través de los errores. El codificador continúa siendo compartido. Una segunda GRU de 36 componentes estima si hay evidencia de cruce y su fase. El reloj usa hasta dos ventanas posteriores y una distribución de fechas. Hay una pérdida adicional que compara los miembros de cada pareja.
- Los controles nulos y todavía activos entrenan la abstención, sin obligar a la salida de detención a representarlos. La familia sin pronóstico omite su pérdida y los errores del juez. La familia auxiliar aprende ambas salidas, pero el juez no ve los errores. La tercera familia los usa y la cuarta añade una perturbación del contraste local. Tres inicializaciones comunes por familia permiten contrastes apareados. Las familias se entrenan de nuevo por separado.

La comparación se hace entre predicciones de color diferencial. No equivale a medir perfusión de forma directa. Los errores de las ventanas se solapan, de modo que su suma no constituye evidencia estadística independiente. Un error compartido de localización puede afectar a ambos pronósticos.

## Reloj y decisión

Como control óptico complementario se ajustan curvas monotónicas, bifásicas y con pausa, incluyendo versiones con respuesta cromática cóncava. Se contrasta el mejor ajuste de recuperación con alternativas de meseta residual y evolución tardía mediante los valores y las diferencias temporales. Se usan dos contrastes de color y dos transformaciones de intensidad. Las formas de las curvas comparten supuestos con el simulador, una limitación para generalizar.

Los descriptores de las seis redes con competencia, los relojes de 80, las comparaciones físicas y los errores de pronóstico alimentan dos clasificadores de árboles, una regresión logística y tres regresores de tiempo. Se exportan las tablas numéricas y se comprueba su equivalencia con el modelo ajustado. El selector nunca recibe una clase, pareja, semilla ni tiempo real al interpretar un archivo. El umbral se fija antes de abrir los resultados de examen. La puntuación interna no es una probabilidad clínica. La emisión nueva espera 9,90 s desde la retirada estimada. No se proclama detección en vivo.

## Qué se separó

| Etapa | Manos | Películas | Origen |
|---|---:|---:|---|
| Entrenamiento GPU | 720 | 4.320 | Banco 74 y dos cohortes de 78 |
| Selección del paso | 100 | 600 | Confirmación de 79 |
| Aprendizaje del selector | 220 | 1.320 | Primera prueba de 80 y escuelas A y B de 81 |
| Calibración del selector | 160 | 960 | Confirmación de 80 y ajuste de 81 |
| Examen | 120 | 720 | Prueba reforzada y testigo |
| Desafío de inversión | 24 | 144 | Amplitud baja en cruces y alta en detenciones |

Las 192 variantes de cámara de 80 son estrés adicional sobre manos antiguas. No se cuentan como manos nuevas y no constituyen evidencia de generalización. El banco inicial de GPU excluyó de la pérdida 44 perfiles fallidos en entrenamiento y 6 en selección de paso. La lectura de examen conserva las abstenciones en el denominador. En las cohortes intervenidas se modificó el contraste tisular y la ganancia de cámara independientemente. [Diseño y controles del simulador](simulador/README.md).

El análisis previo de Gemini Neon sugirió controlar el prefijo común, la inversión de amplitud, las falsas señales en tejido vecino, la actividad tardía y la calibración. El control espacial sustituye los 13 puntos por posiciones del eje del dedo y usa las dos posiciones restantes como referencias. Es una perturbación en los perfiles. No comprueba por sí sola la anatomía ni representa un video negativo adicional.
