# Capilar 584–588 · Protocolo de investigación

Se pregunta cuánto valor aporta medir la respuesta a dos iluminadores adicionales con códigos distintos. La hipótesis es que una sombra puede reproducir el color ambiental sin reproducir las dos respuestas. Las tres vías comparten la cámara, el tejido, la perspectiva y parte del ruido. La independencia se refiere a la excitación óptica. No presupone independencia estadística.

## Experimentos

- **584.** Simular series de 13 puntos y testigos, más dos incrementos de luz obtenidos de ocho exposiciones simétricas por instante. Comparar con el lector 582 intacto usando idéntica serie pasiva. No usar variables del generador para decidir.
- **585.** Entrenar en GPU cuatro réplicas por representación. Cámara pasiva, cámara más A, cámara más A y B, y la misma combinación con diferencias y trayectorias normalizadas. El comparador de una sola vía conoce exactamente los mismos instantes. Los controles tienen contrapartes con idéntica información pasiva. Estimar tanto T90 como el estado de la recuperación.
- **586.** Ajustar una curva por vía óptica, comprobar que se sostenga bajo el 10 % de déficit y estimar discrepancias y error. Estudiar niveles de intensidad además de cocientes de color. Las matrices de brillo se obtienen de las mismas lecturas activas y no se suministran al entrenamiento neuronal.
- **587.** Combinar las pruebas y elegir cuándo abstenerse con desarrollo y calibración, cerrando el código antes de abrir los resultados. No elegir umbrales con los restantes bancos. Nunca emitir ante datos incompletos. Una abstención no equivale a una prolongación.
- **588.** Evaluar una vez en familias nuevas, variación adversa, cuadros sintéticos a través de la rutina Swift y reto físico con sombras comunes. Exponer incluso los casos idénticos, pérdidas del capturador y cobertura nula. Guardar cada decisión.

## Qué se exige

El reloj parte del inicio de la retirada anotada externamente. La observación llega hasta 10 s para confirmar cruces de hasta 8 s. Acierto si el error absoluto es estrictamente inferior a 0,5 s. Dividir los aciertos por todas las llegadas, incluidas las abstenciones. Informar también el error en las cifras emitidas, la franja de 6 a 8 s y la de 7,5 a 8 s. Contar tiempos en controles y anticipaciones de llegadas posteriores a 8 s por separado.

No promover si aparece un falso positivo nuevo o una nueva anticipación por identidad de toma frente a 582, aunque mejore el balance total. No afirmar mejora general sin transferencia a cuadros. Mostrar el efecto de agrupar por familia y separar tasas por banco. Incluir las copias imposibles en el resultado principal. En una pareja idéntica cuesta una falsa alarma cada acierto. La cuenta de casos idénticos no se facilita al lector. No trasladar estas cifras a personas. No se programa emisión de luz en el iPhone, no se usan videos privados ni la reserva 2.1.5.
