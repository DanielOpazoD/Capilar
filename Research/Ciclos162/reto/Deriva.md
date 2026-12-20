# Prueba simétrica de deriva cromática

Se reutiliza el diseño simétrico fijado en la serie 108 con nuevas manos. Se reserva para la evaluación después del cierre del candidato. No se usa para escoger soluciones ni ajustar parámetros.

La hipótesis es que el cambio cromático artificial se confunde con la recuperación del tejido y puede inducir una fecha retrospectiva anterior a su inicio. En el examen ordinario esta perturbación solo se aplica a detenciones. Este complemento la aplica también a las recuperaciones verdaderas para medir tanto las admisiones erróneas como los aciertos perdidos. Se mantiene separada la prueba factorial de foco y movimiento.

Se asignan 48 manos sintéticas con semillas 7900001 a 7900048. Las 24 primeras usan el contraste aumentado de prueba y las siguientes el habitual de testigo. La mitad de cada grupo utiliza cada familia de cámara. Se aplica el diseño del simulador 82 a la rama de recuperación larga, con cuatro manos por combinación de grupo, cámara e intervalo del T90 de la recuperación gemela. Los intervalos son de 4 a menos de 6 s, de 6 a menos de 8 s y de 8 a menos de 9,5 s. Cada mano produce cuatro MP4.

| Índice | Recuperación | Intervención |
|---:|---|---|
| 0 | Completa | Ninguna añadida |
| 1 | Detenida | Ninguna añadida |
| 2 | Completa | Deriva cromática local |
| 3 | Detenida | Misma deriva local |

Se conservan la geometría, el tejido, la óptica y la trayectoria de cada par 0–2 y 1–3. La deriva se genera en la capa del tejido antes de codificar, con el operador multiplicativo del índice 9 del simulador 82. El cambio tiene perfil espacial gaussiano y temporal sinusoidal al cuadrado. El multiplicador RGB es uno más la intensidad local por (0,18, −1, −0,54). La intensidad máxima se sortea de 0,11 a 0,31. El inicio se sortea entre T90 − 0,20 y T90 + 0,10 s con tope de 9,10 s. La duración se sortea entre 0,55 y 1,75 s con tope al final de los 10 s. El estímulo se asocia al T90 gemelo **en ambos estados**. No permite medir robustez frente a cualquier momento o distribución cromática.

Las comparaciones previstas son los cambios en cobertura, aciertos y error en 0 frente a 2, los falsos positivos en 1 frente a 3 y la estabilidad temporal entre versiones. La unidad es la mano. Se conservan clips no distinguibles y perfiles ausentes. Las claves y los metadatos no son entradas predictivas. La comparación del prefijo de imagen con las observaciones intermedias sirve para detectar dependencias de fotogramas posteriores. No certifica causalidad en videos reales.
