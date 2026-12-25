# Reproducir Capilar 522–526

El informe [Capilar526.html](Capilar526.html) es autocontenido. Para repetir los cálculos desde el ZIP, entrar en Research/Ciclos522. Requiere Python 3.12, NumPy, PyTorch y OpenCV en CPU. No se necesita Google Cloud. Usar Python con aserciones activas.

```bash
export PYTHONPATH=../Ciclos516:../Ciclos510:../Ciclos504:../Ciclos498:../Ciclos492:../Ciclos444:../Ciclos456:../Ciclos462:../Ciclos468:../Ciclos474:../Ciclos480:../Ciclos486
python3 -Bu evaluar526.py
python3 -B -m unittest pruebas522 pruebas525 pruebas526
python3 -B historial526.py
python3 -B limites526.py
python3 -B panel526.py
```

El ZIP contiene las señales extraídas, las referencias separadas de cada película sintética y los pesos. No contiene videos reales, credenciales ni películas de simulación. El lector no recibe metadatos de la simulación. El control por hash detecta modificaciones locales y no prueba una fecha ante terceros. El sello inicial se corrigió antes de puntuar el examen tras encontrar, en 27 archivos históricos, un índice de lote usado en lugar del tiempo en auditar523.py. Solo cambia ese hash. No cambiaron red, regla ni examen. Un entorno numérico distinto puede introducir variaciones de redondeo.

## Repositorio completo

Con los entornos del laboratorio local se puede reproducir también la extracción en un área nueva. La generación reutiliza el código de 520 con las semillas independientes de 526. Los MP4 intermedios se ubican en build/ciclos516/banco526 y las señales individuales en build/ciclos522/individual. La reconstrucción de Zonas526 es para visualización y auditoría después de inferir.

```bash
source entorno.sh
bash simular526.sh render
"$P" -B extraer526.py
"$P" -B guardar526.py
"$P" -B referencias526.py
"$P" -B evaluar526.py
"$P" -B lector526.py --video archivo.mp4
```

La política ya está fijada. Para estudiar el desarrollo en los cuatro bancos anteriores se usaron historia526.py, predecir526.py y desarrollo526.py en ese orden. La matriz histórica del entrenamiento 525 es la de 517, con los mismos identificadores e integridad. Se mantienen 569 manos para ajuste y 127 para selección de estado. Cuatro semillas por variante, omitiendo un pliegue de ajuste cada vez. Se comparan todas las redes sin elegir una ganadora sobre el examen. Ver [modelo](train525.py), [tarea de entrenamiento](nube/entrenar525.py), [registro de ejecución](nube/Nube.json) y [restauración](nube/Restauracion.json). El cálculo con espera es una estimación del cómputo de la ronda y no equivale a la factura de la cuenta.
