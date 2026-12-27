**Supuestos cuestionables**
1. *Bidireccionalidad*: con prefijos idénticos hasta 5,93 s, el futuro no es identificable antes; una red bidireccional puede filtrar evidencia tardía hacia 3,8 s o promediar ramas divergentes.
2. *Concordancia de relojes*: falla si ambos comparten confusores (cámara móvil, halo, falange, códec).
3. *Ramas separadas*: duplican capacidad y desalinean umbrales para una misma señal física.
4. *0 o 1 falso en 864*: carece de potencia para separar 136, 154 y 166; seleccionar ahí sobreajusta antes de congelar.

**Método concreto**
- Entrenar un **codificador compartido** con invariancia RGB–comprimido (calibración mínima por dominio), contrastando las 13 regiones frente a halo, falange y cámara móvil.
- Desacoplar **localización causal** y **verificación posterior**: una cabeza causal de riesgo discreto (38 pasos y sin cruce) propone la fecha solo con pasado; otra verifica persistencia posterior sin retrocederla.
- Suprimir herencias automáticas y congelar arquitectura y umbrales con cota superior de falsos positivos antes de las 240 manos.

**Prueba falsable de falsos finales**
En pares idénticos hasta 5,93 s, aplicar **truncamiento y empalme contrafactual**: unir ese prefijo a colas de (a) cruce en 6,02 s, (b) detención y (c) cámara móvil o códec sin cruce. **Refutación**: rechazar si admite cruce en el prefijo truncado, (b) o (c); si fecha antes de 5,93 s en (a); o si la cola altera puntuaciones previas.
