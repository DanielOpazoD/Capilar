# Capilar 600 · ¿Aporta el anillo una pista temporal artificial?

[El generador 596](dominio596.py) transmite en un 24 % de las familias parte de la trayectoria positiva a tres puntos periféricos. La referencia espacial podría así revelar el tiempo buscado incluso ante una interrupción. [Esta prueba](sensibilidad600.py) fuerza la contaminación en las 320 familias nuevas, de la semilla 6030000 a la 6030319. Usa una copia en memoria del generador y verifica que coincida el bloque que se interviene.

* **Anillo** conserva la trayectoria positiva de la familia en tres de los ocho testigos.
* **Testigo** sustituye esa trayectoria por la de otra familia antes de la captura simulada. Conserva los mismos tres puntos, la amplitud, el color y el desfase espacial del receptor.

Se permutan las 320 trayectorias una sola vez por familia, sin donaciones a sí misma. El primer sorteo simple dio una correlación de 0,149 entre las duraciones. Antes de evaluar predicciones se equilibraron los ocho estratos del generador. Hay cinco pares en cada una de las 64 combinaciones posibles y la correlación final es −0,00674. Las demás fuentes de cambio, incluida la iluminación extendida, se mantienen.

Cada banco contiene 2.560 filas emparejadas por identificador, con 320 llegadas, 1.920 controles y 320 llegadas tardías. Se comprueba la igualdad exacta del reposo, las 18 zonas restantes, el movimiento y la verdad programada. Todas las filas muestran cambios en ambas representaciones pasivas. Se confirmó la reproducción exacta de cinco familias tras guardar los datos.

Para reproducir, desde Research/Ciclos596 con NumPy instalado, ejecutar

    source entorno.sh
    "$P" -B sensibilidad600.py

En build/ciclos596 se guardan anillo y testigo, cada uno con los campos x y prior en NPZ y los datos por toma en JSON. Conviene comparar por pares los cambios de decisión, los errores sobre las mismas llegadas y las falsas confirmaciones. Una caída mide sensibilidad a esta contaminación extrema. Podría intervenir también el propio cálculo de la referencia espacial. La prueba por sí sola no identifica el mecanismo aprendido ni estima la frecuencia de contaminación en el iPhone.
