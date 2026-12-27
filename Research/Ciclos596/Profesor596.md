# 596 · Qué observa 588B al enseñar al lector pasivo

[Simulación de luces](profesor596.py) · [Pruebas](pruebas596p.py) · [Lector de investigación 588B](../Ciclos584/lector588.py)

El profesor dispone de dos iluminadores hipotéticos. El alumno debe decidir solo con la señal pasiva. La pregunta es cuánto de la respuesta del profesor puede inferirse a partir del color, la textura, los testigos periféricos y el movimiento del teléfono.

## Cómo se emparejan las escenas

1. Se conservan las 20 muestras anteriores a la compresión y las 101 muestras desde el inicio de la retirada hasta 10 s. Se calculan los cuatro canales pasivos con la transformación de 576, igual que en 584. La escena proporciona 13 puntos centrales y ocho testigos. Para el ensayo activo se agregan los puntos centrales y se toman tres testigos espaciados en la periferia.
2. Se estima la amplitud inicial como el cambio de log(G/R) central frente al reposo y a la mediana de los testigos. Se limita a 0,009–0,095. El simulador conoce la fracción latente de recuperación y aplica a ambas luces el déficit de tejido multiplicado por esa amplitud. Por convenio de los generadores usados, una trayectoria latente completamente nula significa ausencia de blanqueamiento. Este convenio no representa un dedo blanqueado que permanezca sin recuperación durante toda la toma.
3. La diferencia entre el cambio ambiental observado y la respuesta modelada se acopla en distinta proporción a cada foco. Se varían ganancias, deriva, giro, sombras sobre uno o ambos haces, perturbación de un testigo, ruido y saturación. La semilla fija los mismos factores para las ocho intervenciones. Cambiar los nombres, el tiempo objetivo, el orden o el canal ideal sin reflejo no altera los fotones simulados de una toma.
4. Se usan los códigos simétricos de ocho subexposiciones de 584. Su proyección cancela una constante y una deriva lineal aditiva ideal. Se calculan contrastes, dispersión de testigos, ruido previo, validez y cambio de brillo. El formato final es luz de 101 × 12 y brillo de 101 × 4 por toma. El lector 588B incorpora su veto de contaminación común de los testigos.

## Qué se puede concluir

El profesor tiene acceso indirecto a la trayectoria latente a través de este modelo óptico. La separación simulada depende de cuánta luz parásita se transmita a ambas fuentes. No se ha reconstruido una escena física única que garantice todas esas respuestas al iluminar un pulpejo real. Tampoco se ha medido la sincronización de ocho subexposiciones en un teléfono. Los pesos del profesor se mantienen congelados y su abstención puede indicar tanto incertidumbre como ausencia de cruce.

Dos señales pasivas idénticas pueden proceder de causas distintas y generar salidas activas distintas. Si el alumno recibe exactamente los mismos datos, no podrá acertar en ambos casos mediante una decisión determinista. La prueba de copia conserva este límite. Los canales activos y la trayectoria latente deben quedar fuera de las entradas del alumno durante la inferencia.

## Verificación técnica

En un ensayo previo de funcionamiento con semillas 6028000–6028015 del simulador 590, el profesor emitió cifras en 7 de 16 recuperaciones y en un control mixto. En otras 16 familias del generador 594, semillas 6028016–6028031, emitió 4 cifras en recuperaciones y ninguna en controles. No emitió cifras en las 32 pendientes. Estas semillas son de desarrollo. No constituyen un examen y el recuento de cifras no establece su exactitud.

Con las rutas de 596, 590, 584, 576, 570 y 564 en PYTHONPATH se puede ejecutar `python3 -B -m unittest pruebas596p`. Se comprueban los canales pasivos, el aislamiento de las etiquetas, la pareja indistinguible, la demodulación, los datos inválidos y una lectura individual con los pesos publicados.
