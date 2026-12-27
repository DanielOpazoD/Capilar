# Reproducción de Capilar 402–406

## Paquete extraído

Abrir Capilar406.html sin conexión. Cuadros406.html presenta ejemplos seleccionados de las películas, con dos niveles de compresión por escena. El análisis del lector es retrospectivo y el selector de cuadro solo cambia lo que se visualiza. Los tiempos parten de la retirada, aunque el cursor empiece en la primera ventana de 0,50 s.

Con Python 3.12 y NumPy, desde una copia de la carpeta y sin desactivar aserciones, se pueden verificar los pesos y repetir la contabilidad y el panel con los datos guardados. No se solicita facturación.

```bash
python3 -B verificar402.py
python3 -B metricas406.py
python3 -B pares406.py
python3 -B auditoria406.py
python3 -B balance406.py
python3 -B respuesta406.py
python3 -B panel406.py
python3 -B -m unittest pruebas402 pruebas406 pruebas406i pruebas406b prueba_transferencia406b
```

Con Node, Chrome y Playwright se pueden usar también `node navegador406.cjs Capilar406.html` y `node navegadorCuadros406.cjs`. La variable SCREENSHOTS especifica una carpeta para las capturas. El paquete contiene pesos, código y resultados de esta ronda. Los modelos anteriores, MP4, datos de trabajo y entorno completo se requieren para ejecutar el lector de video o repetir el ensayo desde los píxeles.

## Repositorio completo

Partir de una copia separada con la preparación de [396–400](../Ciclos396/Reproducir.md) y los ciclos históricos. La comprobación de huellas protege archivos, modelos, calibración y código de decisión. El lector llama a los verificadores previos. No sobrescribir una ejecución registrada si una plataforma produce otros resultados. Los pesos ya entrenados se pueden reutilizar. La [nota del entrenamiento](nube/README.md) explica el cálculo en Google Cloud.

```bash
cd Research/Ciclos402
source ./entorno.sh
mkdir -p "$V/nube"
"$P" -Bu restaurar402.py
"$P" -Bu datos402.py
"$P" -Bu previos402.py
"$P" -Bu informacion405.py
"$P" -Bu inferir402.py
"$P" -Bu desarrollo406.py
"$P" -B -c "from lector406 import verify; verify()"
bash simular406.sh render
"$P" -Bu pruebas406b.py --audit
"$P" -Bu pixeles406b.py
bash original406b.sh
"$P" -Bu transferencia406b.py
bash simular406.sh capture
bash simular406.sh profiles
"$P" -Bu evaluar406.py
"$P" -Bu pares406.py
"$P" -Bu auditoria406.py
"$P" -Bu balance406.py
"$P" -Bu panel406.py
"$P" -Bu cuadros406.py
"$P" -B -m unittest pruebas402 pruebas403 pruebas404 pruebas406b prueba_pares406b prueba_transferencia406b pruebas406i pruebas406
```

Para comprobar un video autorizado, definir MOV con su ruta y ejecutar `"$P" -Bu lector406.py --video "$MOV"`. La captura sincronizada y el ensayo del codificador de Apple se explican en [406i](Camara406i.md). La comparación física RGB y H.264 está en [406b](Diseno406b.md). Las parejas de originales sin comprimir usadas en la auditoría no se entregan al lector, que trabaja con un solo archivo en cada lectura.

## Lectura de tablas

En Evaluacion406.csv, T es el T90 del generador y está vacío en los controles. start y origin son las retiradas programada y detectada. valid significa perfil disponible. Los resultados auxiliares de perfiles no válidos deben ignorarse. Las columnas con sufijos _side, _t y _at son categoría, tiempo interno e instante absoluto de confirmación. El lado −1 es corto, 1 es prolongado, 0 equivale a incertidumbre de lado y una celda vacía a abstención. Las claves base, principal, revisada, anterior, previa, v388, ultima, referencia y final identifican 334R, 364, 370R, 376, 382, 388, 394, 400 y 406.

En Resultados406.json, valid cuenta cifras confirmadas después del cruce, joint exige además error absoluto menor de 0,5 s y categoría correcta. useful incluye también el reconocimiento de un cruce prolongado. fp cuenta controles respondidos y confirmaciones anteriores al cruce. under y over cuentan las confusiones entre lados. new usa 334R y changes permite escoger referencia. gate aplica el plan por archivo y serie. bootstrap y vs400 usan 10.000 remuestreos de manos completas por lado y serie frente a 376 y a 400 respectivamente. En cada media se cuenta el número de réplicas con denominador disponible.

En Curvas406.json, target es el déficit del simulador, prior el estimado por 400 y multi el de 406. trace estima el cruce por instante usando toda la observación. fit, stalled y density provienen del ajuste histórico de 394. Los campos info, spread y postVote tienen las limitaciones descritas en [405](Informacion405.md).

## Prueba exploratoria de velocidad posterior al examen

Para repetir el cálculo del resumen desde los dos JSON incluidos, ejecutar `python3 -B respuesta406.py`. Para repetir además la generación y la lectura desde el repositorio completo, con el entorno de arriba y los datos de esta serie disponibles, usar lo siguiente.

```bash
bash desafio406.sh render
"$P" -Bu desafio406.py read
"$P" -Bu continuo406.py
"$P" -Bu respuesta406.py
```

La clave de escena se conserva en los tres tiempos. Identificar un archivo por la clave junto con T y comprobar su huella. La primera lectura registra el reloj condicionado a menos de 8 s y las decisiones desde el lector sellado. La segunda extrae de los mismos píxeles la mediana de toda la distribución temporal, la masa desde 8 s y la salida del especialista. Se comprueba que coincidan los archivos y la salida de la clase prolongada antes de unir ambas. Las predicciones internas incluyen abstenciones.
