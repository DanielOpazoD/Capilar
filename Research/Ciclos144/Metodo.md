# Cómo trabaja el lector 148

[Protocolo previo](Protocolo.md) · [Esquema del entrenamiento](r146/Banco.json) · [Prueba con luz intercambiada](intercambio149.py) · [Lector local](lector148.py)

## Objeto de medición

El objetivo del simulador es el tiempo desde el inicio de la retirada hasta el primer cruce del 90 % de su trayectoria de recuperación del color. El algoritmo estima ambos instantes. En una toma real la retirada visible y la descompresión efectiva pueden no coincidir. Tampoco se conoce directamente la recuperación sanguínea. Las estimaciones de color no son medidas directas del flujo ni fracciones de capilares abiertos.

El atlas sigue 127 puntos del pulpejo en 13 zonas y dos grupos de referencia de 8 y 15 parches. El estimador toma como referencia óptica una imagen de reposo registrada antes de la compresión. Calcula 38 ventanas de 250 ms centradas entre 0,5 y 9,75 s tras la retirada estimada. Decide en el instante lógico de 9,9 s de esa escala temporal. No se pretende que el procesamiento sea instantáneo. El seguimiento y la elección de la retirada son retrospectivos. Una prueba de causalidad del codificador sobre perfiles ya registrados no demuestra que todo el procesamiento de video sea causal.

## 144 · Qué se ha separado

Se convierte RGB a una aproximación lineal, se aplica logaritmo con regularización y se resta el reposo de cada parche. Para cada referencia se conservan mediana de tres canales, desviación absoluta mediana y calidad del seguimiento. Las comparaciones en [campo144.py](campo144.py) usan las mismas ventanas temporales.

| Familia | Tejido y reposo interior | Contorno | Falange |
|---|---|---|---|
| Halo | Sí | Sí | Excluida |
| Falange | Sí | Excluido | Sí |
| Tejido | Sí | Excluido | Excluida |
| Conjunta | Sí | Sí | Sí |

Las familias se entrenan por separado con tres semillas emparejadas. Se bloquean los valores, la calidad, la dispersión, el peso de transferencia de cada fuente excluida y los canales donde se mezclan ambos reposos externos. Persisten un blanco, sensor, movimiento, compresión y errores de localización comunes. La separación de entradas no demuestra independencia estadística.

## 145 · Cómo se intenta refutar la hipótesis

[Gemini Neon](r144/Neon.md) sugirió contrastar las ramas aisladas y el efecto de intercambiar sus referencias. Su hipótesis de un error común es plausible. Una correlación alta por sí sola no identifica su causa. También se conservó el color ideal simulado como objetivo de entrenamiento por ventana. Nunca se alimenta una rama con el objetivo o con el color final de la toma como indicador de lo que sucederá.

La [prueba de aislamiento](pruebas145.py) modifica por separado los descriptores de cada referencia, los canales históricos y las ventanas futuras. Comprueba también una toma sola y en lote. La [prueba de intercambio](intercambio149.py) sustituye sólo la serie externa por la del mismo individuo simulado con el foco en el estado opuesto. Compara los errores en las tres últimas ventanas. Los intervalos descriptivos son percentiles de 10.000 remuestreos pareados por mano. Alterar descriptores es una intervención artificial. La prueba mide dependencia funcional y no demuestra por sí misma la causa física de un error.

## 146 · Qué aprendieron las redes

Se usó el banco sintético del ciclo 140 con 6.968 perfiles de entrenamiento y 480 de verificación. Cada red procesa diferencias cromáticas locales, gradientes respecto a zonas vecinas y cambios cada 250 ms. Cinco convoluciones temporales causales usan dilataciones de 1, 2, 4, 8 y 16. Las salidas abarcan el déficit de color, evidencia de cruce y persistencia, color intrínseco reconstruido de cada zona, escala de error y proyección híbrida exponencial y neuronal. La escala entrenada con una pérdida de Laplace es una estimación de error. No se la interpreta como un intervalo de confianza calibrado.

El ponderador parte de la inversa de la suma del cuadrado de esa escala y un suelo de 0,022 al cuadrado. Penaliza la dispersión, los saltos, la mala calidad de registro y el desacuerdo cromático. La rama de tejido tiene una penalización fija. El cálculo conserva la dispersión entre ramas como incertidumbre adicional, sin reducirla automáticamente por el número de redes. Se compara con las cuatro ramas puras y con el estimador anterior. [Implementación](referencias144.py).

## 147 · Confirmar antes de fechar

Los 19.519 perfiles de desarrollo, incluidos los del anterior examen 143, se usan para comparar reglas. La decisión exige la persistencia óptica anterior, déficit ponderado de hasta 10 % en tres ventanas consecutivas, votos favorables y corroboración entre al menos dos de las tres familias que excluyen alguna referencia. También exige superar un margen de seguridad. No calcula una fecha para decidir si procede dar una cifra.

Se ajustan los modelos lineales en los primeros 18 bancos. Se comparan 14 mezclas de evidencias, incluidas dos que aprenden pesos no negativos frente a los controles más difíciles. El límite de cada mezcla es el máximo entre los controles que pasan la persistencia más un margen de 0,10 desviaciones de la puntuación de desarrollo. Se vuelve a calibrar dejando fuera cada una de cinco rondas recientes y se priorizan menos falsos en esas rondas y más recuperaciones utilizables. Es selección sobre desarrollo, con reutilización de datos. El examen 149 evalúa la regla elegida sin modificarla.

El reloj revisa sólo los casos confirmados. Combina discrepancias entre proyecciones vencidas y observaciones, estimaciones históricas y velocidades locales. Se comparan diez opciones de corrección en seis particiones por grupos de manos. Una conserva los rasgos temporales anteriores. Las demás añaden los nuevos. El ajuste se limita a 0,65 s. El programa comunica 8–10 s a partir de 8 s y conserva las cifras internas para evaluar. La ausencia de evidencia deja la toma sin confirmar.

## 148 · Prueba y reproducción

Las [240 manos nuevas](simulador/README.md) se reparten entre tres bancos. El código y los parámetros se congelan antes de abrir el examen. Se conserva cada registro sin seguimiento. El denominador de los errores y de la precisión son las fechas válidas. Los falsos incluyen anuncios en controles y antes del cruce. El [contraste pareado](contraste149.py) remuestrea manos, preservando todas sus intervenciones. Para precisión y error medio se excluyen las réplicas sin cifras en alguna versión y se conserva en el JSON el número de réplicas efectivas.

La comprobación individual desde MP4 cubre cada emisión de 148 y 142, los fallos del seguimiento y una muestra determinista de las otras tomas por semilla y posición. Es una comprobación de coherencia con el lote en este Mac. El entorno de ejecución y los modelos anteriores son necesarios para inferencia. Desde el directorio Research/Ciclos144 del repositorio completo se puede ejecutar lo siguiente.

```sh
. ./entorno.sh
../../build/r63/verificar/.venv/bin/python -B lector148.py r149/estres-0-0.mp4 r149/estres-1-1.mp4
```

Para comprobar los resultados guardados en el ZIP con Python 3.12 se puede ejecutar lo siguiente desde la carpeta extraída.

```sh
python3.12 -B verificar149.py
python3.12 -B auditoria/pruebas.py
python3.12 -B pruebas149.py
python3.12 -B nube/auditar.py
python3.12 -B contraste149.py
python3.12 -B relectura149.py
```

La reserva 2.1.5 sigue excluida. El material corresponde a investigación técnica con simulaciones. El examen comparte la familia de simulación del desarrollo. No se ha establecido precisión en pacientes, superioridad sobre el conteo humano ni funcionamiento en tiempo real en un iPhone.
