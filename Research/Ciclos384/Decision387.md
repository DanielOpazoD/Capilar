# Candidato 388 antes de puntuar las pruebas nuevas

El candidato usa las 16 redes con igual peso para decidir si hay suficiente evidencia de recuperación. Cuando la evidencia favorece una cifra lenta antes de 8 s, combina tres tiempos por mediana. El primero es la lectura revisada por 382, el segundo es el centro con mayor masa de la distribución en su entorno y el tercero es la mediana del reloj entrenado por pares condicionada a terminar antes de 8 s. El tercer valor proviene del grupo con reloj común y penalización de ordenación. El condicionamiento por sí solo puede adelantar la estimación y solo se utiliza tras decidir qué lado se acepta. Las cifras rápidas confirmadas mantienen el tiempo de 382. Ante riesgo de una recuperación más larga, se comprueba la compatibilidad del ajuste con el lado conocido. Se conserva la hora de comprobación de 376, incluso cuando cambie el tiempo interno.

La nueva admisión exige seguimiento, calidad de detalle, coherencia espacial, déficit final pequeño, límite de luz descendente y apoyo de dos generaciones de redes. En el caso prolongado también se exige avance mínimo, déficit todavía visible al segundo ocho y respaldo de las correcciones de luz anteriores. Una predicción compleja con poco detalle y discrepancia entre lectores puede suspender una lectura. La regla exacta está en [politica387.py](politica387.py). Todas las decisiones son retrospectivas. Las familias se contrastan sustituyendo la combinación y el reloj auxiliar por un único grupo de cuatro redes.

Se usaron los 6.944 intentos abiertos para explorar las decisiones. Hay 408 perfiles de calibración, excluidos del entrenamiento y de la selección de época pero disponibles para explorar reglas. Las temperaturas escogidas para clase y tiempo fueron 1,0 y 1,1. En la exploración inicial el grupo por pares aislado añadió cuatro alarmas frente a 376. Por ello se prueba el conjunto como responsable de la admisión. Ninguna variante puede reemplazarlo retrospectivamente al abrir la prueba.

| Desarrollo, casos ≥6 s | Cifras | Aciertos | Error medio | Prolongados correctos | Alarmas en todos los intentos |
|---|---:|---:|---:|---:|---:|
| 376 | 386 | 196 | 0,604 s | 22 | 83 |
| 382 | 405 | 212 | 0,544 s | 22 | 60 |
| Candidato | 400 | 233 | 0,494 s | 24 | 54 |

La política candidata no añadió ninguna alarma ni confusión de lado en los abiertos frente a ninguna de las cinco referencias. En los últimos 840 intentos abiertos se pasó de 45 a 41 cifras lentas frente a 376, de 17 a 23 aciertos y de 0,860 a 0,547 s de error medio. La pérdida de cobertura en esa serie es un riesgo explícito. Las reglas se seleccionaron en esos datos y solo el examen de 388 es nuevo.

[Desarrollo por grupo](Desarrollo387.json) · [Protocolo](Plan.md) · [Temperaturas](Calibracion387.json)
