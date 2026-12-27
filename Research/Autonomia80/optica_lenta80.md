# Capilar 80 · Extensión óptica a cruces lentos

Se repite el [protocolo óptico](optica80.md) sobre los originales de índice 2 y 3 de las mismas 16 manos. Cada una aporta un cruce de 6,13–9,39 s y una detención. Siete manos usan guante. Son tres brazos por película, con 16 positivos y 16 controles por brazo. Las 96 variantes no añaden manos independientes. Se conservan aparte del bloque inicial de 96 variantes de cruces más rápidos.

Se usan los parámetros, la textura, el pliegue, la iluminación y la cadena de procesamiento fijados antes de esta ampliación. El tejido, la oclusión y el movimiento se vuelven a calcular desde la geometría de la película lenta. El controlador de exposición responde a su propia secuencia. Los prefijos deben coincidir entre cada cruce y su detención hasta el primer cambio visible en los originales. Esto no implica que la pareja lenta y la rápida deban tener los mismos píxeles.

Los archivos de entrada del lector son `build/r80/luzlenta/clips/<key>.mp4`. El manifiesto `build/r80/luzlenta.json` conserva el mismo formato que `optica.json`. El campo `paired` enlaza la película original, mientras que `seed` agrupa las comparaciones a nivel de mano. Estas claves y el resto de la información del simulador se reservan para evaluación. No sirven como variables de entrada del modelo.

Desde `Research/Autonomia80`, después de generar las películas originales y el bloque óptico inicial, la reproducción se hace con los siguientes comandos.

```sh
P="$PWD/../../build/r63/verificar/.venv/bin/python"
. ./entorno.sh
"$P" -B optica_lenta80.py
"$P" -B optica_lenta80.py --audit
```

La generación también admite dos procesos separados mediante `--worker 0` y `--worker 1`. La auditoría comprueba las identidades, las etiquetas, la separación de claves respecto al bloque original, los archivos por SHA-256, la correspondencia del atlas, la decodificación completa a 30 fps y la primera diferencia de cada par. El [resumen de integridad](optica_lenta80.json) no incluye predicciones.

La auditoría confirmó los 48 prefijos de pareja completos. Ninguna variante adelantó la primera diferencia. El retraso máximo respecto al original fue de un cuadro en cada brazo, unos 33 ms a 30 fps. La huella SHA-256 del manifiesto óptico inicial sigue siendo la registrada en su auditoría.
