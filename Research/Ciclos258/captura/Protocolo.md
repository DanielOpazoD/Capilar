# Capilar 262 · Cómo registrar una comparación instrumental

El modo **Señales 256** mantiene el formato de archivo. Los dos contrastes locales de 262 se calculan a partir de sus siete series. La adquisición ordinaria y el algoritmo de tiempo de relleno no cambian. Este protocolo describe futuras pruebas de cámara. No se ha comprobado en un dispositivo físico durante esta ronda.

## Preparación y registro

1. Obtener autorización. Usar un soporte y evitar identificadores. Comenzar por un patrón de color inmóvil con cambios de intensidad programados y una superficie estable como control.
2. En **Prueba de cámara · Laboratorio**, elegir **Señales 256**. Colocar el teléfono vertical. Al estudiar una mano, comprobar con el operador que el cuadrado central y los cuatro blancos periféricos corresponden al pulpejo, y los dos amarillos a zonas descubiertas de la falange. Los siete son fijos. El archivo numérico no permite comprobar la identidad anatómica después.
3. Seleccionar **Fijar luz y medir señales**. Esperar a que empiece la captura. Si hay una maniobra autorizada, incluir el reposo y el inicio de retirada, identificarlos por separado y conservar la observación de interés hasta 10 s tras la retirada cuando sea posible. El límite técnico de la toma completa es 40 s. El origen del archivo es el primer cuadro.
4. Revisar el número de pares, huecos, bloqueos y saturación. Comparar las secciones **Centro frente al anillo** y **Testigo cercano frente al lejano**. Revisar también la comparación con cada testigo del laboratorio anterior. Una inversión entra en el recuento de atenuaciones. Un cambio de color lento puede quedar por debajo de la condición de amplitud de la prueba rápida.
5. Si está autorizado, usar **Guardar señales en JSON…** y seleccionar **En mi iPhone**. Cerrar sin guardar para descartar las señales. Esta vía no escribe archivos de video. El teléfono procesa imágenes en memoria y las señales numéricas pueden ser sensibles. No incluirlas en Git, la carpeta de distribución ni servicios remotos.

## Qué se puede verificar

Desde la carpeta de auditoría, con Python 3 y NumPy, usar una de las dos modalidades.

```sh
python3 -B parejas262.py /ruta/local/captura.json
python3 -B parejas262.py /ruta/local/captura.json --referencia /ruta/local/externa.json
```

La herramienta imprime resultados agregados en la terminal. Revisa versión, orden y posición de zonas, recorte, cámara, emparejamiento y tiempo. Rechaza pares con desfase superior a 4 ms y cortes de reloj. Excluye de cada ventana los fallos de bloqueo, huecos superiores a 50 ms y zonas necesarias con al menos 5 % de verde ≤1 o ≥254. La interfaz de la app indica por separado los fallos de bloqueo y calcula los contrastes en pares con verde utilizable. La herramienta exige además bloqueo continuo al comparar las ventanas.

Cada señal es `2,2 × ln(verde)`. Se calcula el verde del anillo como mediana de las medias de los cuatro cuadrados periféricos. Las diferencias en logaritmos dan los contrastes. La unidad depende de esta escala de cámara. Se recogen tanto señales individuales como diferencias centro–anillo, centro–cercano, centro–lejano, anillo–lejano y cercano–lejano. Una variación compartida por centro y anillo puede cancelarse. Un cambio entre testigos puede corresponder a movimiento, iluminación o tejido. Ninguna diferencia se interpreta como perfusión por sí sola.

Se mide el error absoluto del **cambio** entre dos instantes separados unos 250 ms, con tolerancia ±25 ms y preferencia por el inicio más antiguo en caso de empate. `mae` usa todas las ventanas válidas. Para `informative` el cambio de la primera vía debe alcanzar 0,010 en magnitud. `losses` cuenta una reducción de al menos 25 % proyectada al signo de esa vía. `reversals` son cambios de signo entre los informativos. `thresholdOnlyDecoded` cuenta cambios que alcanzan 0,010 solo en la segunda vía. Ninguno de esos recuentos representa falsos positivos de T90. Las ventanas comparten cuadros.

## Referencia instrumental opcional

La referencia externa debe medir por separado las mismas siete zonas. Debe estar calibrada en la misma escala de verde de 8 bits y sincronizada de forma independiente con el origen de la captura. El siguiente fragmento ilustra el formato de **un cuadro** con valores ficticios. Un archivo útil necesita la serie completa.

```json
{
  "schema": "external-green-v1",
  "calibrated": true,
  "synchronized": true,
  "frames": [
    {"us": 0, "green": [130, 122, 123, 128, 119, 120, 124]}
  ]
}
```

Orden de las zonas en vertical, con el extremo distal arriba

1. Centro.
2. Superior izquierda.
3. Superior derecha.
4. Inferior izquierda.
5. Inferior derecha.
6. Testigo cercano.
7. Testigo lejano.

Usar microsegundos enteros relativos al primer cuadro de la toma. La herramienta exige reloj creciente, elige el cuadro más próximo a cada muestra directa a un máximo de 4 ms y rechaza reutilizaciones. Solo compara ventanas con cobertura común en las tres vías. No se ajusta un desfase a posteriori. La declaración de sincronía y calibración debe tener respaldo experimental externo. El formato no lo demuestra. Un cronometraje aislado o una copia del mismo video no proporcionan esa referencia óptica independiente.

Para validar el valor de la vía directa, repetir el mismo patrón ante cámara fija y con desplazamientos conocidos. Registrar los movimientos fuera del JSON y contrastar las repeticiones por toma, sujeto, dispositivo e iluminación. La fase con personas necesita además una referencia temporal independiente, protocolo de anotación y revisión del mismo tejido. Una medida de fidelidad del códec no responde si se alcanzó el T90.
