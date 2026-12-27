# Reconstrucción contrafactual de la señal

La pregunta es cómo habría cambiado el contraste del pulpejo en esa ventana si se apagara el foco adicional del simulador. El objetivo es la trayectoria obtenida de otra toma con el mismo tejido, geometría, calendario y cámara. Las tomas se registran por separado y se alinean en el mismo tiempo físico. Esto incluye errores de seguimiento, exposición y compresión. La verdad de referencia es óptica y simulada.

## Representación

Se siguen 25 parches del pulpejo y dos grupos de 18 en la falange. El lector previo también dispone de otra malla de 25. En cada prefijo válido se muestrean 46 instantes entre 0,60 s desde la retirada estimada y 0,14 s antes de terminar el prefijo. La referencia de reposo puede impedir una lectura. Se excluye como entrada de la nueva estimación del desplazamiento temporal.

Se corrigen variaciones por canal compartidas con la falange. El contraste se define como 100 × (ln B + 0,45 ln G − 1,45 ln R), centrado respecto a los últimos cuatro instantes de cada prefijo. Esta transformación es una hipótesis del modelo. Su escala no representa saturación, volumen de sangre ni el porcentaje del T90. La red compara diferencias espaciales, pendientes entre canales, excesos de luminancia, saturación y dos hipótesis de sustracción de luz tras linealizar aproximadamente con exponente 2,2.

Dos redes aprenden la corrección común y local a lo largo de la trayectoria. Se entrenaron sobre 15.859 ventanas de 2.812 manos previas a 55. Había 10.573 parejas con y sin foco de 1.788 manos y 5.286 ventanas sin foco cuyo objetivo era conservar la señal. Se penalizaron los errores por parche, en la trayectoria media y en los cambios entre instantes. Cada red centra su propia cola antes de promediar. El lector recibe una sola toma.

## Comparación de cuatro señales

| Señal | Error absoluto por parche | Error de la curva media |
|---|---:|---:|
| Contraste medido | 7,625 | 6,319 |
| Sustracción fija | 6,576 | 4,875 |
| Compresión de cámara y tinte estimado | 6,930 | 5,134 |
| Reconstrucción aprendida | 2,214 | 1,211 |

Los valores son unidades de contraste. La diferencia por parche fue de −5,41 unidades, con intervalo del 95 % de −6,07 a −4,78 al remuestrear manos. Se usaron 579 de 960 parejas principales, 290 de 432 con luz simple y 76 de 144 con luz doble. Las 591 parejas sin mapa comparable limitan la conclusión. En el control de identidad, al reemplazar los colores por los de la toma sin foco conservando las variables auxiliares de la otra toma, el cambio absoluto medio fue 0,045 unidades.

## Propagación e incertidumbre

El indicador de dirección suma las diferencias de correlación entre parches vecinos en ambos sentidos, con retardos de 0,30, 0,60 y 1 s. Se cuenta inversión cuando el producto escalar de ambos vectores de dirección es negativo al invertir la luz. También se cuentan vectores pequeños cuya orientación es incierta. Esta comprobación mide sensibilidad al cambio de iluminación, sin determinar la dirección verdadera de la perfusión.

| Recorrido | Pares | Original | Proyección de 56 | Reconstrucción |
|---|---:|---:|---:|---:|
| Simple | 92 | 88 | 51 | 25 |
| Doble | 24 | 10 | 4 | 10 |
| Total | 116 | 98 | 55 | 35 |

En doble exposición disminuyó el error de contraste de 10,37 a 2,44, pero la dirección siguió invirtiéndose en 10 de 24. La proyección previa conserva utilidad. Un modelo puede reconstruir bien la media y perder la distribución entre puntos.

La banda óptica utiliza el máximo por mano del error de la trayectoria media dividido por 0,85 más el desacuerdo medio entre las dos redes. En 394 manos históricas de 55 se fijó un multiplicador de 6,301 para cobertura nominal del 90 %. Cubrió todos los instantes y pares disponibles de 236 de 260 manos evaluables (90,8 %), incluidas 21 de 26 con doble exposición. No se usa como intervalo de T90. La incertidumbre sobre el momento del cruce persiste.

## Impacto en segundos

Se entrenaron dos pares de relojes de igual arquitectura con el mismo muestreo y orden, usando trayectorias observadas o reconstruidas. De 50.100 ventanas históricas se eligieron 42.854 y 42.932 por inicialización. Cada red conserva la normalización de su propia muestra. En 1.792 ventanas evaluables tras el cruce, antes de filtrar por permiso de lectura, el error de los candidatos bajó de 1,178 a 1,096 s. Con brillo fue de 1,460 a 1,315 s en 970 ventanas. Esos candidatos no son cifras comunicadas al usuario.

La calibración posterior de 57 usa 8.674 observaciones de 1.233 manos históricas de 55 y 56 con separación de cinco pliegues por mano. Estima residuos de tiempo y apoyo al cruce por separado. Los errores de los relojes están correlacionados. La aprobación requiere el resto de los controles definidos en [Decision.md](Decision.md). El código conserva la comparación de los cuatro brazos, incluido el cambio de reloj sin nuevos permisos.

[Datos ópticos](datos/Reconstruccion.json) · [Lecturas por serie](datos/Resultados.json)
