# ¿Puede la cola de la grabación alterar las primeras ventanas?

Diagnóstico complementario tras el sello. El lector 83 ya comprueba la máscara temporal de su red a partir de un perfil fijo. Aquí se repite además el seguimiento con otras imágenes posteriores al corte. El análisis es exploratorio, ajeno a la selección del lector o de su política.

## Diseño

Se eligen las primeras tres manos de cada cámara en prueba y testigo, con los índices de mano 1, 2, 3, 25, 26 y 27 de cada brazo. Se usan las películas 2 y 3 de cada mano, recuperación larga y detención correspondiente. Los 24 MP4 corresponden a 12 manos y no se sustituyen si falla la lectura.

1. Se decodifican los cuadros de seguimiento a 48 × 80 con `reposo69.decode`. Se llama a `previo80.engine().muestra` para obtener la retirada estimada y las coordenadas. Con ese resultado se remuestrea el color del MP4 original mediante `atlas80.extract` y se compacta con `banco81.compact`.
2. El corte se fija a los 4,875 s de la retirada estimada en la primera ejecución. Sobre copias independientes de los cuadros pequeños se repite el proceso sin modificación, congelando el último cuadro previo al corte y, por separado, invirtiendo los tres canales. Las dos intervenciones cambian solo cuadros estrictamente posteriores. Se coteja la identidad del prefijo y la huella SHA-256 del MP4, que queda intacto como fuente de color de alta resolución.
3. Un control adicional invierte solo el RGB futuro del perfil compacto ya extraído. Mantiene intacta su calidad. El prefijo incluye reposo y las 18 ventanas con cierre de 0,625 a 4,875 s. La intervención en el perfil comprueba la red independientemente del seguimiento.
4. En cada película, los perfiles disponibles se evalúan juntos con las doce redes de `inferir83.predict`. Si la posición de la retirada cambia, se restringe la comparación a las ventanas que terminan antes o en el corte en ambas ejecuciones. Se informan aparte las discrepancias con retirada constante. La comparación por índice de ventana no elimina el efecto de un origen desplazado.

## Lectura del informe

Desde `Research/Optica83`, cargar `. ./entorno.sh` y ejecutar `python -Bu futuro83.py` una vez sellada la ronda. Se verifica el sello antes y después de la ejecución. El informe `Futuro.json` contiene el hash del sello y el del script. El diagnóstico se agregó fuera de la lista de archivos del sello del lector.

- `missingOriginal` registra los MP4 sin perfil original. No se puede definir un corte en esos casos. Entre los que sí tienen perfil se distinguen `lost` y `comparable`. Una pérdida no se imputa como igualdad.
- `changedProfile` cuenta cualquier diferencia en el RGB o calidad de las 15 regiones del perfil compacto, incluido el reposo. `maxXY` describe el desplazamiento máximo en píxeles de las 150 posiciones iniciales del atlas antes del registro local a resolución 144 × 256.
- `changedOutput` cuenta las películas con diferencia absoluta superior a 0,000001 en al menos una de las nueve salidas de las doce redes en alguna ventana útil. `maxOutput` agrega magnitudes en escalas heterogéneas. `maxDate` expresa en segundos el cambio máximo de la fecha media propuesta por las redes respecto de su propia retirada, antes de admisión. `byDate` y `rows` conservan el detalle por cierre de ventana y por caso.
- Una diferencia al repetir sin modificación requiere examinar reproducibilidad. Una variación del control de perfil exige revisar la máscara temporal o la tolerancia numérica. Si estos controles son estables y cambian los primeros perfiles al modificar solo imágenes posteriores, el proceso de extracción utiliza información futura en esos ejemplos.

La inversión es extrema y puede invalidar el seguimiento de toda la secuencia. Una pérdida informa sobre disponibilidad retrospectiva y no demuestra que cambiara una predicción temprana todavía calculable. Las intervenciones no recodifican el MP4, no prueban un lector en directo, no cuantifican cambios en el T90 final admitido y no estiman la frecuencia clínica de estos efectos. La estabilidad en estas manos no prueba independencia para cualquier video.
