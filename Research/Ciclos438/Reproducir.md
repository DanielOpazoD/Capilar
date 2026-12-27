# Capilar 438–442 · Reproducir los resultados

## En el paquete sin conexión

Abrir [Capilar442.html](Capilar442.html) para explorar los 960 perfiles del banco sellado, o [Observador.html](Observador.html) para medir doce escenas de otro banco con el resultado oculto. El segundo archivo contiene esos doce clips sintéticos H.264. Ambos paneles funcionan en archivos locales y no envían respuestas.

Para repetir los cálculos a partir de las predicciones guardadas, usar una copia del paquete y Python 3.12 con NumPy. Conservar activas las aserciones.

```bash
python3 -B verificar438.py
python3 -B metricas442.py
python3 -B auditoria442.py
python3 -B panel442.py
python3 -B compresion440.py
python3 -B movimiento442.py
python3 -B codificacion442.py
python3 -B -m unittest pruebasPolitica442 pruebas442 pruebasTejido439 pruebasObservador441 pruebasAnalisis442
```

Las comprobaciones de los paneles requieren Node, Playwright y Chrome.

```bash
node navegador442.cjs Capilar442.html
node testObservador.cjs
```

La tabla Evaluacion442.csv contiene un registro por archivo. T es el cruce simulado y start la retirada verdadera en la película. origin es la retirada estimada. Los lectores anterior, prev430, prev436r y final corresponden a 376, 430, 436R y 442. El sufijo _t contiene los segundos desde la retirada, _at el momento de la decisión dentro del video y _side el lado del umbral de 8 s. El signo −1 indica una cifra anterior al umbral y 1 la categoría prolongada. Una respuesta en un control o una decisión anterior al cruce se registra como falsa alarma. Un error de lado se registra por separado.

## Desde los píxeles en el repositorio

Se necesita el historial del laboratorio y el entorno de [432–436](../Ciclos432/Reproducir.md). El paquete distribuido incluye las predicciones, programas, pesos nuevos y el piloto. Los videos y matrices de trabajo completos permanecen fuera del ZIP. Estos comandos no solicitan recursos de nube.

```bash
cd Research/Ciclos438
source ./entorno.sh
mkdir -p "$Z7/nube"
"$P" -B -c "from lector442 import verify; verify()"
"$P" -B lector442.py --video /ruta/video.mp4
```

Para regenerar desde cero en otra copia, preparar los seis bancos históricos hasta 430 y las dos series de 436, incluidos los archivos de trabajo en build/ciclos432. Los pesos GPU de 438 ya se incluyen. El entrenamiento y la procedencia se detallan en [nube](nube/README.md). Ver los pasos de [439 y 440](Tejido439.md) para regenerar los contrastes de compresión sobre los históricos.

```bash
"$P" -Bu datos438.py
"$P" -Bu inferir438.py
"$P" -Bu entrenar441.py
"$P" -Bu desarrollo442.py
"$P" -Bu generarObservador.py
bash simular442.sh render
"$P" -Bu pruebas442b.py --audit
uv run --with av==19.1.0 --with numpy python -Bu pruebas442b.py --full-yuv
uv run --with av==19.1.0 --with numpy python -Bu pixeles442b.py
bash simular442.sh capture
bash simular442.sh profiles
"$P" -Bu pruebas442b.py --profiles
"$P" -B -c "from lector442 import verify; verify()"
"$P" -Bu evaluar442.py
"$P" -Bu auditoria442.py
"$P" -Bu movimiento442.py --extraer
"$P" -Bu panel442.py
"$P" -B -m unittest pruebas438 pruebasTejido439 pruebasObservador441 pruebasPolitica442 pruebas442b pruebas442 pruebasAnalisis442
```

Si falla una huella por cambios de plataforma o bibliotecas hay que comprobar su procedencia y separar el nuevo experimento del original. La prueba de movimiento por toma se añadió después del examen y no interviene en la decisión sellada. Las relecturas individuales se seleccionan en evaluar442.py. Se incluyen todos los archivos con respuesta final, cambios de lado frente a referencias, duplicados y controles periódicos.
