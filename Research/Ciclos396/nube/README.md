# Aprendizaje de los cuatro estados y de los relojes

Cada clip aporta 38 ventanas con 96 rasgos ópticos y temporales. La tabla de [huellas](matrices.json) identifica las matrices comprimidas y los módulos que añaden los últimos 24 rasgos. Se usaron 6.230 ejemplos de 858 manos para optimizar pesos y 898 de otras 82 manos para elegir el punto de parada. En el Mac se reservaron 896 perfiles de otras 82 manos para elegir temperaturas por pérdida logarítmica y error de la distribución acumulada. Es desarrollo interno. El banco 400 permaneció aparte.

Los archivos enviados fueron el tensor de entrenamiento y verificación, [el modelo](../train396.py) y [el ejecutor](entrenar396.py). El tensor incluye etiquetas para calcular las pérdidas. Solo entran los rasgos observables a las redes. En cada lote de 160 se seleccionan 40 parejas de recuperación y detención y 80 ejemplos al azar. El objetivo incluye orden relativo dentro de la pareja. En la inferencia cada video se procesa solo.

La rama de cuatro estados tiene parámetros propios, tres bloques temporales y una lectura que compara las ventanas de alrededor de 8 s con las de antes y después. Comparte entrada, escala global de recorte de gradientes y elección de época con el reloj. Las probabilidades no son pruebas estadísticamente independientes. El reloj usa cinco bloques dilatados, atención y dos expertos. La salida por ventana se estima retrospectivamente a partir del perfil completo.

| Índices | Rasgos | Combinación de relojes |
|---|---|---|
| 0–3 | 80 | Mezcla de puntuaciones |
| 4–7 | 96 | Mezcla de puntuaciones |
| 8–11 | 80 | Mezcla de distribuciones y supervisión por familia |
| 12–15 | 96 | Mezcla de distribuciones y supervisión por familia |

Las semillas 39601 a 39604 se repiten en los cuatro brazos. Dos trabajos de dos tareas ejecutan un índice de cada brazo por tarea. Se usa AdamW y un ciclo de tasa de aprendizaje, con un máximo de 3.200 pasos por índice. La GPU conserva el mínimo de la pérdida de verificación. El registro de cada red está en pesos/colorN.json con el recuento real de pasos, la trayectoria, el entorno y la huella de su archivo de pesos. La recepción verifica integridad y parámetros finitos. [Nube.json](Nube.json) conserva las métricas de ejecución sin credenciales. Los importes son estimaciones de cómputo. No se incluye la configuración temporal de la cuenta en el paquete.
