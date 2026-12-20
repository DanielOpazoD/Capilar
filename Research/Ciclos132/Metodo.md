# Qué mide Capilar 136 y cómo se puso a prueba

## Dos preguntas distintas

**¿Se puede anticipar el color?** En cada ventana se estima la fracción de cambio de color que falta para volver al reposo. Se pronostica esa fracción a 0,5, 1 y 2 segundos. El objetivo es el cambio de color simulado. No equivale al volumen de sangre ni al porcentaje de capilares perfundidos. La referencia de reposo del simulador sirve para evaluar. El programa recibe imágenes.

**¿Hay evidencia para fechar el T90?** El reloj empieza al iniciarse la retirada. Se busca el 90 % de recuperación de la amplitud del cambio y se conserva ese corte. El lector necesita una toma completa. Decide a los 9,9 s de la retirada estimada. La cifra interna se acota al dominio de entrenamiento de 0,50 a 9,75 s. Desde 8 s el lector comunica una sola categoría hasta 10 s. Si no confirma el cruce, lo deja indeterminado. Si pierde el tejido, lo comunica aparte. Un modelo que anticipa el color puede equivocarse de lado en el 90 %. No basta su pronóstico para admitir un caso.

Una curva ideal de recuperación exponencial sería R(t) = 1 − 10^(−t/T90). Entonces T95 ≈ 1,301 × T90 y T99 = 2 × T90. Si T90 es 7 s, el 95 % llega a 9,11 s y el 99 % queda fuera de la observación. El 100 % exacto es asintótico en este ejemplo. Se permiten otras trayectorias, incluso detención y rebote. En el [ensayo histórico](r132/Identidad.json), 31 de 32 parejas lentas tenían la misma trayectoria previa al cruce en dos recuperaciones con y sin rebote. En 22 la separación posterior superó cinco puntos. Por eso se evalúan incertidumbre y controles por separado.

## Diseño y decisión

1. **132.** Se fijaron [criterios](Protocolo.md), horizonte, controles y [distribución del reto](reto/Intervalo.md). [Consulta](r132/Consulta.md) y [respuesta de Gemini Neon](r132/Neon.md). Se incorporaron el contraste con proyecciones simples y las discrepancias entre pronósticos ya vencidos y la nueva estimación. Estas discrepancias no son errores contra la verdad del simulador.
2. **133.** Se entrenó una primera combinación de seis fechas anteriores. Se incluyen el 130, la propuesta del 124, el 85 con sustitución cuando falta y tres estimadores del 128. Son propuestas correlacionadas. Se compararon 54 configuraciones en las mismas admisiones del 130. Se separaron por banco seis grupos históricos y se comprobó que ninguna mano estuviera en dos grupos. Se reutilizaron los exámenes antiguos hasta el 131 como desarrollo. Los resultados de selección tienen optimismo por construcción.
3. **134.** Se entrenaron cuatro familias con tres réplicas cada una, en seis L4. Se usaron 6.968 perfiles de 718 manos y 480 perfiles para seleccionar el paso. Las redes reciben 38 ventanas de 244 variables con referencias de luz y trece zonas. Hay convoluciones temporales que sólo consultan el presente y el pasado del perfil, cuantiles del déficit (10, 50 y 90), probabilidades de haber alcanzado 90, 95, 99 y 100 % en el instante evaluado, detección de cruce y fecha. Se perturba la señal óptica y se penaliza la discordancia entre variantes de una misma recuperación. [Red y pérdidas](r134/red134.py) · [Historial](r134/Entrenamiento.json).
4. **135.** Se agregaron tres fechas del 134 en el mismo orden que las del 128 (rama especializada, promedio refinado, promedio condicional). Se compararon 90 configuraciones de pesos y correcciones. Un método estima el coste relativo de cada motor y su error con signo. Otro optimiza directamente el error robusto de la mezcla. Ambos usan calidad óptica, dispersión entre fechas, forma temporal y coherencia de pronósticos vencidos. La mezcla puede desplazar la referencia 130 hasta 0,85 s antes del factor de interpolación. Los pesos son contribuciones relativas, no probabilidades de acierto.
5. **136.** Se evaluaron 24 reglas de admisión históricas, separadas de la mezcla de fechas. Se exige consenso y evidencia de recuperación. Para agregar una cifra deben superarse filtros de calidad y el máximo de controles candidatos históricos más 0,06 desviaciones del puntaje. El detector usa señales temporales pero no corta por fecha propuesta. Se congelaron [política](r135/Politica.json), [código y pesos](r137/Sello.json) antes de ejecutar el examen nuevo, denominado 137. El número del examen no indica un sexto ciclo.

## Alcance de los resultados

Las 240 manos nuevas son sintéticas. Cada video se cuenta en cobertura aunque no produzca perfil. Un falso incluye anunciar antes del cruce o dar cifra a un control. Se compara cada identidad frente a 82B, 85 y 130. Los cambios de cobertura y precisión se remuestrean por mano. No se suman bancos con mezclas deliberadamente diferentes. En [dos parejas](reto/Colisiones.md) el codificador borró del archivo las diferencias entre desenlaces. Se mantuvieron las cuatro tomas.

Para el pronóstico se alinean las ventanas a la retirada real sólo al puntuar. Cada ventana termina 0,125 s después de su centro. El horizonte nominal de 1 s supone 0,875 s desde la última imagen de la ventana. Para puntuar desde antes del T90 se exige que la ventana termine antes del cruce. Se contrasta con mantener la estimación presente y con extrapolar su trayectoria. Los resultados condicionados al destino entre 90 y 100 % se conocen sólo retrospectivamente. El origen fijo de 5,75 s evita elegir el mejor instante después de ver la curva. La prueba de prefijos verifica la red sobre perfiles ya registrados. La retirada y el seguimiento se obtienen retrospectivamente. No se ha demostrado causalidad de extremo a extremo en cámara.

Las bandas de cuantiles son nominales. Se ensayó por separado ampliarlas según el peor fallo de cada mano histórica del 131, en los tres plazos de la ventana fija. El 131 también intervino en desarrollo. La cobertura empírica no garantiza que se conserve al cambiar de cámara o en tejido real. [Informe de pronósticos](Pronostico.md). La reserva 2.1.5 quedó fuera de esta ronda.

## Revisión local

En la carpeta de resultados, con Python 3.12, ejecutar cada línea por separado. El veredicto científico puede ser negativo aunque la verificación técnica termine sin errores.

```sh
python3.12 -B verificar137.py
python3.12 -B comprobar_relectura.py
python3.12 -B pruebas137.py
python3.12 -B auditoria/pruebas.py
python3.12 -B nube/auditar.py
python3.12 -B contraste137.py
python3.12 -B pesos137.py
python3.12 -B informeCola.py
python3.12 -B tablas137.py
```

Para inferir desde MP4 se necesita el repositorio completo con sus motores previos y entorno de investigación. El ZIP incluye el informe, ejemplos, pesos nuevos y auditoría. No incluye el repositorio completo ni las cachés de entrenamiento. Desde Research/Ciclos132 en el entorno de desarrollo del Mac se puede probar así.

```sh
. ./entorno.sh
../../build/r63/verificar/.venv/bin/python -B lector136.py r137/137-0-0.mp4
```
