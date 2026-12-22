# Capilar 280 · Protocolo de banco con fotodiodo independiente

Este ensayo usa un patrón luminoso preparado, sin personas ni maniobras clínicas. La aplicación recibe un archivo local de medidas después de grabar. No controla ni alimenta el instrumento.

## Preparación

1. Fija el iPhone en vertical frente a una superficie difusora de intensidad variable. El parche central debe cubrir todo el cuadrado central de la guía, incluso con pequeñas vibraciones. Mantén estables los otros seis parches. Separa una segunda fuente de luz para la baliza, en el recuadro celeste a la misma altura que el centro. Aísla ópticamente los dos estímulos.
2. Usa un fotodiodo externo con respuesta lineal conocida, orientado al mismo parche central y con respuesta espectral adecuada. Una vía óptica dividida o dos vistas verificadas del mismo difusor permiten comparar el mismo estímulo. Un segundo sensor óptico detecta la baliza. Ambos sensores y la línea digital de disparo deben quedar registrados en el mismo reloj. El brillo solicitado por software, un segundo análisis de la película o una copia de la señal directa no son referencias físicas independientes.
3. Mide en oscuridad el desplazamiento de la vía central. Comprueba linealidad, ausencia de saturación, bandas de frecuencia, diafonía y estabilidad en ambos niveles. Define cotas conservadoras de error de cuentas y latencia antes de la toma. La app no puede comprobar el origen físico del archivo. El valor de oscuridad, la incertidumbre y la geometría deben documentarse localmente. Si falta esa calibración, el patrón de pantalla 268 permite comprobar solo el reloj.
4. Haz primero una comprobación de interferencia con ambos niveles constantes mientras parpadea la baliza. El análisis 280 requiere dos anclas de distinto nivel y por ello rechazará un ensayo completamente plano. Revisa la señal plana en el registrador antes de comenzar el ensayo de tiempo.

## Secuencia de una toma

Mantén la grabación completa por debajo de 40 s. La app examina como máximo los 10 s posteriores al disparo. La secuencia del banco sintético dura 14 s.

| Instante respecto del disparo | Señal central esperada |
|---|---|
| Al menos desde −2,0 s | Nivel que representa el 100 % de la trayectoria |
| Entre −1,85 y −1,35 s | Ancla final estable |
| Alrededor de −1,10 s | Paso al nivel que representa el 0 % |
| Entre −0,80 y −0,30 s | Ancla inicial estable |
| Desde −0,25 s hasta disparar | Seguir en el nivel inicial |
| 0 s | La línea digital pasa de 0 a 1 y queda en 1 |
| 0 a 10 s | Evolución óptica que se desea estudiar |
| Después de 10 s | Completar la baliza y terminar en nivel bajo |

La baliza necesita entre 5 y 32 pulsos con intervalos irregulares. Como ejemplo de temporización, el banco sintético usa diez pulsos de unos 167 ms, con primera subida alrededor de −2,48 s y última alrededor de +10,45 s. Se necesitan al menos tres cuadros altos por pulso, tres bajos entre pulsos y tres bajos al principio y al final. Mantén los pulsos dentro de 80 a 400 ms y separa sus subidas al menos 450 ms. El intervalo mayor debe superar al menor al menos en 180 ms. Para adquisiciones distintas conviene variar los intervalos interiores de forma identificable. Dos ejecuciones con idéntica baliza pueden ser emparejables aunque pertenezcan a ensayos distintos.

## Formato del registrador

Exporta localmente una tabla CSV. La cabecera es exacta y las columnas están en este orden. El fragmento muestra el formato y es insuficiente por sí solo para ensayar.

```csv
us,counts,beacon,trigger
0,10254,210,0
4000,10255,210,0
8000,10256,210,0
```

* `us` es el tiempo relativo entero en microsegundos, estrictamente creciente, hasta 120.000.000. La separación máxima admitida es 8.000 µs. El ensayo sintético usa 4.000 µs.
* `counts` son cuentas del fotodiodo central antes de restar oscuridad. Deben superar la suma de la oscuridad y su cota de error. No se aceptan más de 60.000 muestras ni archivos de más de 8 MB.
* `beacon` son las cuentas del sensor óptico de baliza en una escala de cuentas compatible. Su excursión debe superar cuatro veces la cota de error. El umbral es el punto medio de los extremos.
* `trigger` vale 0 antes del disparo y 1 a partir de él. Se exige una única subida. Debe ser una señal eléctrica del generador de estímulos registrada por el instrumento.

El conversor acepta números con punto decimal, comprueba continuidad, crea un JSON nuevo con permisos de propietario en macOS y rechaza columnas adicionales. No añade rutas, identificadores o fechas de captura. El siguiente ejemplo **solo ilustra las cotas del banco sintético**. Para hardware real, sustituye las tres cantidades por las de la calibración independiente y cambia `synthetic` por `instrument`.

```sh
python3 -B importar280.py muestras.csv referencia.json \
  --origen synthetic --oscuro 20 --error-cuentas 2 --tiempo-us 500 --independiente
```

`--independiente` confirma que ninguna de las tres señales se originó en las imágenes de la cámara. En el ejemplo sintético la fuente es el generador matemático. En una toma física se requiere el registrador independiente. La cota de cuentas debe ser positiva. La cota adicional de tiempo se indica en microsegundos enteros no negativos. El reloj y las anclas necesitan margen suficiente para las cotas dadas. La app rechaza una referencia con nivel previo inestable, con cambio luminoso anticipado, contraste insuficiente, polaridad opuesta, disparo inválido, marcas perdidas o soporte temporal incompleto.

El formato JSON es `capilar-photodiode-280`. Los campos de cabecera son `schema`, `origin`, `independent`, `dark`, `countError` y `timingUS`. Cada objeto de `rows` incluye los cuatro campos del CSV, con `trigger` convertido a booleano.

## En el dispositivo

1. Abre **Prueba de cámara · Laboratorio → Señales 256** y activa **Baliza de referencia · 268**. Cuadra las marcas, pulsa **Fijar luz y medir señales** y espera a que aparezca «Grabando». Inicia el registro externo y el patrón cuando ambos equipos estén listos.
2. Una vez terminado el patrón, detén la toma. Sin cerrar la pantalla, elige **Comparar con referencia externa…** e importa el JSON de la misma ejecución en Archivos. Mantén los datos en **En mi iPhone**. La app no establece conexiones al sensor.
3. Revisa el número de pulsos, el residuo de sincronización y el estado de cada cruce. Con **Guardar resumen de banco 280…** se exportan únicamente las métricas y tiempos relativos del estímulo. El resumen 271 conserva su función de comparar las dos vías de cámara. Los datos siguen siendo potencialmente sensibles. Guárdalos solo con autorización.
4. Si se prefiere el análisis local en Mac, exporta el par completo con **Guardar señales en JSON…** y utiliza el ejecutable generado por `probar.sh`. El archivo directo aislado sin par decodificado no sirve para esta comparación.

```sh
./medir --comparar captura256.json referencia.json
```

Conserva separados el patrón de prueba y el vídeo de personas. Este protocolo verifica la adquisición óptica de un objeto. Una referencia independiente del brillo del difusor no establece el instante de liberación de un dedo ni la perfusión de un tejido.
