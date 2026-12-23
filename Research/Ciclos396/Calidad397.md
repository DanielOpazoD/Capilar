# 397 · ¿Hay señal aunque falle el registro?

El indicador histórico de calidad usa la mediana del registro espacial. Un valor bajo puede coexistir con una respuesta cromática consistente. [El nuevo módulo](calidad397.py) comprueba si varias regiones cambian en la misma dirección a pesar de esa penalización. Una detención perfectamente visible también puede tener apoyo máximo. La concordancia mide visibilidad y por sí sola no acredita recuperación.

## Representación

Se conservan los 13 pares de contrastes logarítmicos verde–rojo y azul–rojo ya compensados por el lector. Se fija una dirección cromática por región tomando la mediana de las cuatro primeras ventanas visibles, centradas entre 0,50 y 1,25 s tras la retirada. Se normalizan las proyecciones por la amplitud inicial, con un suelo de tres veces el ruido. La ganancia inicial cae en regiones con poco contraste o muy distintas del resto. En cada instante se penalizan las desviaciones de la mediana de las zonas, el componente perpendicular a la dirección inicial y el salto respecto de la señal suavizada. El suavizado simétrico incluye la siguiente ventana, así que el cálculo es retrospectivo.

| Canal | Significado |
|---|---|
| 0 | Peso medio de las 13 zonas, entre cero y uno |
| 1 | Fracción de zonas con peso mayor que 0,4 |
| 2 | Residuo de color proyectado en la dirección inicial y ponderado por zona |
| 3 | Desviación absoluta mediana entre las proyecciones de las zonas |
| 4 | Magnitud mediana de la componente perpendicular |
| 5 | Diferencia ponderada de la proyección con la observación de un segundo antes, o desde la primera ventana si aún no ha pasado un segundo |
| 6 | Contraste espacial proyectado en el patrón de intensidades iniciales, centrado y regularizado para cancelar un cambio aditivo común posterior |
| 7 | Diferencia de las medianas del centro y del borde |

La proyección de color no equivale al porcentaje fisiológico recuperado. La señal inicial ya está afectada por el tiempo oculto de retirada. Un cambio compartido por las 13 zonas puede producir acuerdo espurio. Los perfiles ausentes quedan en cero y deben comprobarse por separado.

## Prueba sobre las 8.744 observaciones históricas

Se utilizó la política anterior de 394 y se seleccionaron únicamente aquellos rechazos cuya primera causa era la comprobación del tejido y que superaban las demás exigencias de esa etapa al sustituir calidad por 0,08. Luego se aplicaron todas las pruebas posteriores sin cambios. Son datos de desarrollo, incluidos muchos perfiles de entrenamiento de 394. Esta prueba de sustitución puntual se mantiene separada del entrenamiento y de la evaluación nueva de 400.

El criterio óptico inicial pide un peso medio de al menos 0,45 y una mediana de la fracción de zonas de al menos 7/13 entre 6,50 y 9,75 s. Después de observar los errores, se exploró añadir el requisito de avance mínimo del lector histórico, drop_min mayor que 0,02. La tercera fila está condicionada por los datos y necesita una prueba independiente.

| Regla de respaldo | Cifras adicionales en recuperaciones | De 6 a menos de 8 s | Aciertos estrictos totales | Alertas nuevas en controles | Subestimaciones nuevas del lado de 8 s |
|---|---:|---:|---:|---:|---:|
| Omitir calidad | 32 | 25 | 17 | 4 | 4 |
| Apoyo óptico | 20 | 16 | 10 | 1 | 1 |
| Apoyo y avance mínimo | 10 | 9 | 6 | 0 | 0 |

Un acierto exige lado correcto y error absoluto inferior a medio segundo. La última regla aportó cifras en seis manos. En el subconjunto de 390, de 66 recuperaciones de 6 a menos de 8 s rechazadas solo por calidad en la etapa de tejido, 18 superaron el apoyo óptico y tres de ellas lograron un acierto tras los demás filtros. También se admitió una detención al 89,9 % de la mano 30501007 con apoyo de 0,732, mayor que el de sus tres contrapartes acertadas. La comprobación de avance conservó dos aciertos de una misma mano y rechazó ese control. Esta concentración no permite estimar la seguridad en manos nuevas.

[Resultados individuales](Calidad397.json) · [Estudio](estudio397.py) · [Nueve pruebas](pruebas397.py). En una copia de la carpeta, basta Python con NumPy para ejecutar las pruebas. Para volver a calcular el estudio histórico se necesitan la copia completa del repositorio, build/ciclos390 con los datos de desarrollo de 394 y los perfiles abiertos de datos396.py. Ejecutar desde esta carpeta con el entorno de investigación activo.

```bash
source entorno.sh
"$P" -B estudio397.py
"$P" -B pruebas397.py
```
