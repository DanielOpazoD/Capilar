# Control secundario del color

En el examen principal, la red predice mejor el nivel final de zonas cuando aún falta recuperación y peor cuando ya ocurrió el T90. En un video real no conocemos esa división. Fijar antes de examinar las 64 manos nuevas una mezcla sin parámetros aprendidos adicionales.

Para cada zona a los dos segundos de la retirada estimada se tienen una media local de los últimos 0,20 s y una predicción del contraste entre 9 y 10 s. Usar como peso de la media local el índice de cruce de la red y como peso del pronóstico uno menos ese índice. Comparar contra las dos alternativas en las 64 manos con recuperación completa, sin acceder a la referencia al elegir el peso. Informar por separado los controles. Promediar los errores por mano y remuestrear manos completas. Esta variante no cambia el T90 ni autoriza una cifra.
