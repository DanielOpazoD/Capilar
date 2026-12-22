# Qué información aportan las imágenes del 281

## Diseño fijado antes del examen

La prueba repite el [cotejo de gemelos del 257](../../Ciclos252/banco/Gemelos.md), la [comparación factorial del 263](../../Ciclos258/banco/Movimiento.md), el [estudio de compresión y perturbaciones tardías del 269](../../Ciclos264/banco/Visibilidad.md) y la [clasificación por etapas del 275](../../Ciclos270/banco/Visibilidad.md). Todas las manos son nuevas. Cada pareja representa una recuperación que cruza el 90 % y un control emparejado que se detiene antes de ese punto. El contraste entre ambas películas usa información que un lector de una sola grabación no tendría.

El reloj de la comparación parte de la retirada programada. Se revisan las imágenes disponibles al T90 conocido de la recuperación y a los 0,25 s, 0,50 s y 1 s siguientes. Los plazos posteriores a diez segundos quedan censurados. En cada plazo se asigna una sola etapa por pareja.

| Etapa | Qué se ha observado hasta el plazo |
|---|---|
| `latent` | En las muestras de 30 fps el déficit de color simulado todavía no supera la tolerancia de separación de 10⁻¹¹. |
| `rgb` | El déficit ya difiere, pero los cuadros RGB de ocho bits antes de codificar permanecen idénticos. |
| `codec` | Los cuadros RGB de entrada ya difieren, pero al decodificar los MP4 originales los píxeles permanecen idénticos. |
| `unavailable` | Las imágenes difieren, pero falta un perfil, los orígenes estimados no coinciden o las ventanas de señal no llegan al plazo. |
| `features` | Los dos perfiles son comparables y sus 92 canales siguen idénticos. |
| `transient` | Los canales ya difieren sin haber alcanzado el criterio de persistencia del color. |
| `persistent` | Los canales ya difieren y se ha observado una diferencia de color persistente. |

Se considera persistente una diferencia entre las medianas de verde menos rojo en 127 puntos de tejido que supere 0,1 unidades RGB en magnitud y conserve el signo durante dos cierres consecutivos. Es un criterio descriptivo. La capa de señales usa el seguimiento retrospectivo de cada película completa.

## Qué ocurre al cambiar la luz o mover la cámara

Cada mano del reto lento y la confirmación aporta cuatro parejas con la misma trayectoria fisiológica. Las condiciones son limpia, foco móvil, movimiento de cámara y combinación de ambos. Se comprueba la igualdad exacta del déficit y del color canónico para cada desenlace entre los cuatro brazos.

[PorMano.json](PorMano.json) cuenta en cuántas de las cuatro condiciones aparece alguna diferencia de píxel o se alcanza la etapa de persistencia. Cada lista se ordena de cero a cuatro. La comparación de píxeles incluye todas las manos. Para la persistencia se excluyen del recuento las manos con cualquier condición clasificada como `unavailable` en el plazo correspondiente. Las parejas todavía idénticas en píxeles cuentan como carentes de diferencias observables. Se informa también si hubo persistencia únicamente en limpio o si se alcanzó en al menos una condición perturbada y faltó en limpio. Este último grupo no exige persistencia en las tres perturbaciones.

La variante de controles cercanos al 90 % usa el máximo de las 38 muestras canónicas entre 89 % y menos de 90 %. [Movimiento.json](Movimiento.json) separa las contribuciones del movimiento, la iluminación, el cruce y sus interacciones en las manos con ocho perfiles y origen común.

## Reproducción de la compresión

Para las parejas aún idénticas al T90, el simulador vuelve a producir ambas películas y verifica que sus huellas SHA-256 coincidan con las originales. Compara los cuadros RGB de ocho bits antes de codificar y recodifica los mismos bytes en H.264 YUV 4:2:0 con CRF 14 y 27. Las posiciones de fotogramas empiezan en cero y un índice de primera diferencia igual a la longitud de la película indica igualdad completa. La comparación se limita a esta selección de casos difíciles. Las variantes temporales se eliminan sin sustituir los MP4 del banco. Se reutiliza el nombre interno `rgb269` del protocolo histórico.
