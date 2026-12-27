# Capilar 81 · Protocolo previo a las métricas de examen

El instante cero es el inicio estimado de la retirada del operador. El objetivo es el T90 del tejido comprimido según la señal latente del generador, dentro de los primeros diez segundos. Una propuesta nueva solo puede anunciarse con el perfil completo a los 9,90 s estimados. El tiempo recuperado puede ser anterior. La referencia principal es 80C desde el mismo MP4 y sin decisiones archivadas. Conservar el motor de la aplicación y la reserva 2.1.5.

## Hipótesis y controles

- A predice el contraste que seguirá a la imagen si el color alcanza el 90 %. B predice el contraste bajo una detención. Ambas producen distribuciones implícitas de trayectorias mediante tres inicializaciones y predicciones puntuales a 0,25, 0,75 y 1,50 s para cada una de 13 zonas. Se comparan los pronósticos únicamente al llegar la ventana correspondiente. No tratar las zonas, horizontes ni fotogramas como muestras independientes.
- Los dos modelos condicionales no cubren por sí solos todas las causas de abstención. El clasificador recibe como negativos también actividad sin cruce y ausencia de señal. Se revisarán por separado junto a detenciones suaves y bruscas.
- Comparar cuatro familias con tres inicializaciones apareadas. Clasificador sin pronóstico, pronóstico auxiliar sin acceso del juez a los errores, competencia explícita y competencia con aumento del contraste local. El efecto del acceso a errores se mide comparando la tercera familia con la segunda, antes de cualquier selector, por Brier de cruce y error de fecha entre positivos. Comprobar preferencia entre gemelos, divergencia anterior al cambio y pronóstico frente a mantener el último contraste.
- Pruebas de fuga en el tensor truncado, control espacial de falange no comprimida y desafío óptico de amplitud invertida. Documentar cualquier dependencia retrospectiva del rastreo. No atribuir al video completo causalidad demostrada solo en el tensor.

## Separación y decisiones

Entrenamiento con 320 manos del banco 74 y 400 manos de 78. Selección de paso en otras 100 manos de 79. Desarrollo de la admisión y corrección de tiempos con material anterior de 80 y 60 manos de ajuste de 81. No usar número de mano, nombre, pareja, simulador, amplitud asignada o tiempo de referencia como características. Una sola política primaria, fijada con su código, pesos y umbrales antes de abrir los resultados de examen. Se permite preparar perfiles desde los archivos mientras se entrena.

Examen agrupado de 120 manos nuevas, 60 de amplitud ampliada y 60 del simulador anterior, con 2 cruces y 4 controles por mano, incluido un cruce de 6 a 9,5 s. Cada banco usa las dos cámaras. Informar resultados por separado y globales. Añadir el desafío independiente de amplitud invertida de 24 manos sin sumarlo al resultado principal. Un falso nuevo por identidad en cualquier grupo impide la promoción. Los falsos incluyen cifras sin cruce y anticipadas. Los fallos de seguimiento permanecen en el denominador. Un acierto requiere error absoluto estrictamente menor de 0,50 s.

Exigir aumento de cobertura y número de aciertos globales y en lentos, sin aumentar error medio ni reducir fracción de aciertos entre cifras válidas. Estimar cambios por remuestreo de manos, sin interpretar como superioridad una ganancia compatible con cero. Examinar precisión entre todas las emisiones, no solo las válidas. Si fracasa la estrategia, conservar los resultados sin adaptar umbrales al examen ni cambiar la app.
