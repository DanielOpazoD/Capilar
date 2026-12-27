# Lectura y política de selección

## Desarrollo fijado antes de abrir las predicciones

Los relojes se entrenan desde cero en 240 identidades. Cada una de las cuatro redes de la comparación principal usa tres semillas iguales entre brazos y la misma arquitectura de 33 canales de señal y uno de posición temporal. Se repiten 50 épocas y se conserva el menor coste de calibración común en diez controles. Solo se emplean los 420 videos de calibración para elegir la época.

| Reloj | Entradas y entrenamiento |
|---|---|
| 346 | Ensamble previo de cuatro redes corregidas y congeladas |
| Directa | Contraste cromático corregido globalmente, escala fija en todas las zonas |
| Forma | Referencia local de cuatro ventanas iniciales y regularización por ruido |
| Pareada | Forma más penalización por deriva al cambiar la amplitud, error en el cambio de tiempo y evidencia de detención |
| Física | Pareada más tres características del perfil de ajuste con origen fijo y amplitud positiva libre por zona |
| Conjunto 350 | Promedio fijo de las seis redes Pareada y Física |

El conjunto 350 es el reloj que se examina frente a 346. No se elige la mejor red tras abrir los resultados. La dispersión entre réplicas y la cabeza de error estimado son variables de confianza sin garantía de cobertura. La comparación de señales linealizadas se añadió al observar el control óptico ideal. Se presenta como exploratoria y permanece fuera del conjunto y de la política. El control empleó las trayectorias ideales de ambas cohortes, sin consultar sus predicciones ni mediciones de imagen. Se informa por separado para evitar atribuir a un conjunto totalmente desconocido esa parte de la exploración.

## Política 351

- **Mezcla, candidato principal.** Mantener el permiso y la categoría de 334R. Si los relojes discrepan sobre los 8 segundos o la categoría era incierta, conservar la medición original. Cuando hay señal, concordancia y apoyo exterior, aprender en el archivo de 850 videos qué fracción de la diferencia temporal conviene incorporar. La validación cruza cinco grupos de manos entre una regresión robusta regularizada con tres penalizaciones y tres combinaciones fijas. Predecir la corrección en segundos limita el efecto de estimar fracciones inestables cuando los relojes casi coinciden. La pérdida suma error absoluto truncado en 2 s y penaliza errores grandes, con crédito por aciertos útiles. El archivo es desarrollo.
- **Filtro.** Conservar solo mediciones apoyadas por la referencia y con evidencia por encima del percentil 5 de las recuperaciones de desarrollo admitidas por 334R con soporte. El filtro ilustra el intercambio entre cobertura y falsos positivos. No rescata.
- **Amplio.** Conservar la mezcla y agregar lecturas que cumplan los límites fijos de calidad, dispersión, error estimado y separación de 8 s, solo si superan en 0,05 el máximo de evidencia de un control o lado equivocado elegible en archivo y calibración. Si no hay ejemplos adversos elegibles, abstenerse de ampliar. Es una alternativa secundaria y debe cumplir los mismos criterios de seguridad. Se penalizan los controles nuevos por identidad incluso si baja el total.
- La evidencia equivale al menor de los seis puntajes de recuperación menos la dispersión temporal, 0,75 veces el error estimado y la mitad del desacuerdo entre relojes Pareada y Física. Las nuevas admisiones se auditan a los 9,9 s desde la retirada estimada. Las demás conservan la marca histórica de 334R a efectos de penalizar anticipaciones. Las predicciones revisadas solo se calculan retrospectivamente, sin simular disponibilidad temprana.

Se revisan aciertos y efecto en la categoría por video. El error común a dos lectores se calcula solo sobre recuperaciones con lectura válida en ambos. Para comprobar la sensibilidad se usan las cuatro películas con seguimiento de cada mano y toda la salida interna, sin tope ni selección por emisión. Se auditan las exclusiones y la pendiente entre tiempos programados y estimados por intensidad. Los intervalos de la comparación principal se obtienen con 10.000 remuestreos por mano dentro de familia y franja primaria. No se reutiliza una cohorte abierta como confirmación de otro ajuste.
