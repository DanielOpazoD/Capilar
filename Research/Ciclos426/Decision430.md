# Candidato fijado antes de evaluar las manos de 430

Se conservaron los dieciséis modelos como conjunto. El brazo individual no se elige en función del examen. El clasificador de cruce y el reloj siguen siendo decisiones separadas. La red de 418 permanece congelada. El tiempo fijo de 426 participa solamente como entrada auxiliar de una regresión robusta, con una influencia limitada. Se conserva el lector 424 como punto de partida y se contrasta con el especialista 429 y la nueva red.

## Selección con los bancos históricos

La semisuma del reloj óptico y la cifra corta de 424 y el rescate de 418 se limitan a las condiciones rápidas. El veto del experto se aplica a una contradicción simultánea de contraste, reloj y observación por zonas. La red nueva también puede vetar un cruce muy improbable con déficit pendiente. En los videos a partir de una cifra candidata de 5,8 s, las correcciones están acotadas. Se pondera la regresión auxiliar al 15 %, el reloj condicional anterior a ocho de la red al 20 % y su mediana general al 15 %. La corrección de tiempo no autoriza cambiar de categoría.

La primera variante recuperó cifras con alta concordancia agregada, pero añadió una confusión de lado a los 8,4 s en el banco 400. Se descartó. El nuevo rescate entre compresiones exige un riesgo interno de prolongación inferior a 0,15 en cada una de las dos generaciones recientes y calidad óptica de al menos 0,35. Se permite menos concordancia agregada cuando se cumplen ambas condiciones y hay déficit residual suficientemente bajo. Los umbrales son empíricos. En la mezcla temporal se incorporó la mediana general porque usar solo la condicionada a menos de ocho deterioró los aciertos de siete a ocho.

| 6 a menos de 8 s | Cifras 424 → 430 | Aciertos | Error absoluto medio (s) | Falsas alarmas totales |
|---|---:|---:|---:|---:|
|400|55 → 55|39 → 38|0,409 → 0,400|8 → 8|
|406|33 → 35|27 → 27|0,300 → 0,307|3 → 3|
|412|46 → 48|31 → 34|0,404 → 0,406|8 → 8|
|418|40 → 43|29 → 36|0,357 → 0,295|5 → 5|
|424|55 → 52|35 → 39|0,478 → 0,388|10 → 7|

En conjunto, de 229 a 233 cifras y de 161 a 174 aciertos lentos. Al sustituir las dos estimaciones auxiliares de tiempo por sus predicciones fuera de banco, la cuenta de aciertos quedó en 170 y el error en 0,369 s. Esta exclusión solo afecta a esos estimadores. El entrenamiento de la red incluye 406 y 412. Los cinco bancos intervinieron en la selección. No son evidencia independiente. Se mantuvieron las 12 confirmaciones de prolongado, sin nuevas alarmas o confusiones de lado frente a 424. Cuatro alarmas ya presentes en 424 continuaron siendo nuevas frente a 376.

Sin especialista se retira el veto y la corrección rápida, se anulan sus rescates y se sustituye su voto por el de 424. Sin ancla se vuelve a estimar la corrección auxiliar excluyendo el reloj fijo. Los cuatro brazos y las dos ablaciones conservan las demás condiciones. Se mantienen los criterios de Plan.md.
