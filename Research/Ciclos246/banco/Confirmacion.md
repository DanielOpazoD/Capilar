# Grupo confirmatorio de la ronda 246–250

La confirmación usa 48 manos adicionales de las semillas 16400001 a 16400048. En cada mano hay cuatro intervenciones, cada una con una recuperación y una detención. Son 192 recuperaciones de 6 a menos de 8 s y 192 controles. Se cruzan las dos cámaras del simulador y los dos niveles de contraste en cuatro grupos de 12 manos. Dentro de cada grupo se asignan tres manos a cada intervalo de medio segundo.

Las entradas se materializan bajo `build/ciclos246/confirmacion` sin escribir en la carpeta del examen 251. La matriz `previoestres.npz` y los archivos `banco/estres/Lecturas.json`, `banco/estres/reto.json`, `banco/estres/x.npy` y `banco/estres/raw/` siguen la estructura de los lectores históricos. El grupo confirmatorio se informa por separado. Sus videos no se suman al denominador primario.

Para reproducirlo localmente, tras preparar el 251 desde esta misma carpeta, ejecutar `nice -n 5 bash confirmar.sh`. La verificación abarca las semillas, las claves y las huellas de archivo frente a todo el historial y el 251. También compara las primeras imágenes de las 48 manos nuevas con las 240 manos del 251 a la resolución del rastreador. Se comprueban las 768 combinaciones de recuperación y control dentro de cada mano, 16 por mano. El informe `ConfirmacionEntradas.json` documenta solo la integridad de entradas.

## Verificación de entradas

Las 48 imágenes iniciales de las manos adicionales son distintas entre sí y de las 240 del 251. Los 384 archivos tienen huellas únicas y se comprobó la separación frente al historial y el examen primario. Se obtuvieron 191 perfiles de 192 recuperaciones y 191 perfiles de 192 controles. De las 768 combinaciones dentro de cada mano, 761 tenían datos en ambos miembros. En ninguna de ellas se detectó igualdad exacta en los tres niveles de comparación del registro. Los dos casos sin perfil se conservan en los denominadores.
