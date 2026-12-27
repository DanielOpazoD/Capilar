# Capilar para iPhone · Prototipo 1.0

Aplicación nativa para iPhone con iOS 17 o posterior. Usa la misma implementación en Swift del modo Pulpejo del Mac, versión 2.1.16. Es experimental. No se ha validado para diagnóstico ni para decidir tratamientos.

## Abrir el proyecto

1. Instala [Xcode](https://apps.apple.com/app/id497799835) en el Mac, con los componentes para iOS. Abre [Capilar.xcodeproj](../Capilar.xcodeproj) desde la raíz. Usa el esquema **Capilar**.
2. Para el simulador, selecciona un iPhone y pulsa **Run** (⌘R). Toca **Probar con una simulación**. La escena está identificada como tal, también en el CSV. Para comprobar la cámara se necesita un teléfono real.
3. Para el iPhone físico, conecta y empareja el teléfono con el Mac. En **Xcode → Settings → Accounts** añade tu cuenta personal de Apple. En el objetivo **Capilar → Signing & Capabilities** elige tu equipo en **Team** y deja la firma automática. Si el identificador ya está ocupado, usa uno propio tanto en la app como en el objetivo de pruebas.
4. Elige el teléfono como destino y pulsa **Run**. Sigue las indicaciones de Apple para [activar el modo de desarrollador](https://developer.apple.com/documentation/xcode/enabling-developer-mode-on-a-device) cuando el dispositivo lo pida. Consulta la [guía de ejecución y firma de Apple](https://developer.apple.com/documentation/xcode/running-your-app-on-simulated-or-physical-devices) si Xcode solicita aprovisionamiento.

El proyecto no contiene certificados ni cuentas. Un archivo de simulador solo se ejecuta en el simulador. La firma para el teléfono debe hacerse con un equipo de desarrollo que tenga acceso al dispositivo.

Para actualizar desde el Mac que ya configuraste, conecta el iPhone, desbloquéalo y abre [Instalar Capilar.command](Instalar%20Capilar.command). El asistente busca un único teléfono emparejado y el equipo de desarrollo de esta aplicación. Si macOS solicita acceso para `codesign`, autorízalo directamente en el llavero. Verifica la firma, el identificador y la vigencia antes de instalar. El programa queda cerrado hasta que lo abras. La opción `--comprobar` solo verifica la conexión y la selección del equipo.

## Hacer una lectura

* **Grabar video** abre la cámara trasera. Mantén el teléfono vertical. Centra la yema en el círculo y deja visible el primer pliegue dentro de las marcas. Tanto el marco como el círculo son guías fijas. El seguimiento automático se calcula al terminar la toma.
* **Guía de luz** examina el centro antes de grabar. Espera un segundo con el pulpejo descubierto. Si aparece un aviso amarillo, corrige el encuadre, la distancia o la iluminación y comprueba si persiste. El círculo puede estar sobre otra zona, un guante o el fondo. Comprueba a simple vista la yema y el foco aunque no haya avisos. Si no se admite esta guía, sigue disponible la grabación normal.
* **Fijar luz y grabar** espera a que se estabilicen el enfoque, el balance de blancos y la exposición y solicita su bloqueo. La configuración usa la cámara gran angular, 1080p, 30 cuadros por segundo, sin audio, con HDR desactivado cuando el formato permite controlarlo. Si no se puede fijar la cámara, vuelve al inicio e importa el original.
* Cuando aparezca **Grabando**, deja el pulpejo descubierto durante 1 a 2 s. Aplica la presión de tu protocolo. El operador puede llevar guantes, la piel que se mide debe quedar visible. Retira el dedo sin arrastrar el pulpejo. Mantén la toma al menos 10 s más, o 15 s si a los 5 s el color sigue cambiando. El máximo total es de 40 s. El contador de la cámara indica la duración de la grabación.
* **Fotos** y **Archivos** permiten analizar un video existente. Elige el original a velocidad normal. El selector de Fotos solicita la representación actual. El proveedor puede entregar una versión editada o descargarla desde iCloud. No siempre se puede reconocer una modificación de velocidad ya incorporada al archivo.
* Revisa la zona rodeada por el círculo durante la reproducción. **Retirada** indica el primer movimiento del dedo que presiona. **Pulpejo** muestra el momento de máxima palidez visible. La curva muestra el porcentaje de cambio de color desde ese tono hasta el color final estimado. El reloj parte de la retirada, incluso cuando la yema aún está cubierta.

## Interpretar la pantalla

| Resultado | Significado |
|---|---|
| Cifra e intervalo | El motor autorizó la presentación del T90 y su rango de incertidumbre. Un destello aún puede confundirse con relleno. |
| Solo intervalo | No se confirmó una cifra suficientemente estable. El tiempo real podría quedar fuera de ese rango. |
| Sin medición | La app muestra el motivo de la abstención o el problema de lectura. No sustituye el tiempo ausente por cero. |

Los cruces de 5 a 10 s con respaldo experimental pueden consultarse por separado cuando el motor lo permite. El piloto no debe usarse para decidir una conducta clínica. La precisión y el rendimiento en un iPhone físico siguen pendientes de evaluación.

En iPhone hay una comprobación adicional antes de presentar una cifra. Se pide otra toma si el modelo de color advierte de un reflejo o si, tras compensar la iluminación global, al menos tres de las cuatro zonas siguen mostrando un posible reflejo. Cuando se activa, se bloquean tanto la lectura completa como su exportación. La regla puede descartar recuperaciones reales y no evita todos los falsos positivos. Los resultados que ya eran solo intervalos conservan los avisos del motor. El cálculo del Mac no ha cambiado.

## Privacidad y datos

El análisis, los dos modelos de Core ML y los filtros se ejecutan localmente. Capilar solicita acceso a la cámara al abrir la grabación. La guía de luz utiliza hasta cinco resúmenes temporales y se apaga al pulsar el botón de grabación. No guarda imágenes ni exporta esos resúmenes. No solicita el micrófono ni acceso completo a la fototeca. Se analiza una copia temporal y se libera al cerrar o cancelar la lectura, una vez concluido el trabajo en curso. El arranque limpia los restos de una interrupción anterior. El archivo de origen no se modifica. Las tomas de la propia app no se añaden a Fotos. No se mantiene un historial.

**Exportar CSV** utiliza el selector de destino del sistema. El archivo contiene las 136 columnas del motor, el modo y el indicador de simulación. Incluye tiempos internos aunque el resultado sea solo un intervalo. Comprueba la columna de presentación antes de interpretar las cifras. El CSV debe tratarse como información sensible. El destino elegido puede sincronizarse con otras cuentas.

## Pruebas

Desde la raíz del proyecto se puede ejecutar lo siguiente.

- <code>bash iPhone/directa328.sh --solo570</code> comprueba la sincronización, las fases de luz, la textura y la oclusión en las señales auxiliares.
- <code>bash iPhone/directa328.sh --solo568</code> verifica los ocho testigos periféricos, la distinción entre cambios comunes y locales y la conservación de las trece señales centrales.
- <code>bash iPhone/directa328.sh --solo564</code> verifica la captura sin película, el rechazo de referencias inestables, las pérdidas de seguimiento y dos pruebas pareadas de señal débil y señal constante a 1080p.
- <code>bash iPhone/directa328.sh --completa --deformar --barrido</code> comprueba desplazamientos por zona, oclusiones y pérdidas de color en un MOV H.264 simulado de 40 segundos en el Mac. Conserva la opción de comparar con traslación común omitiendo <code>--deformar</code>.
- <code>bash Research/Ciclos114/captura/probar.sh</code> comprueba los avisos del círculo sobre píxeles y videos sintéticos. Consulta el [ensayo previo de iluminación](../Research/Ciclos114/captura/README.md) para conocer la geometría y los límites.
- <code>bash iPhone/prueba-mac.sh</code> mide los cinco ejemplos en el Mac. Comprueba los píxeles de referencia y los videos completos, además de la exportación y el borrado de copias temporales.
- <code>bash iPhone/probar.sh dispositivo</code> compila sin firma para iPhone. No instala la app.
- <code>bash iPhone/probar.sh</code> añade la compilación del simulador y la ejecución de XCTest. Requiere Xcode completo y un simulador de iPhone disponible.

Los [resultados de compatibilidad y el origen de los videos](Tests/RGB.md) distinguen la prueba del motor sobre píxeles idénticos de la cadena de lectura completa. Las discrepancias entre decodificadores se registran incluso cuando coinciden las decisiones. Los ejemplos no son una validación clínica.

## Prueba opcional de cámara

**Prueba de cámara · Laboratorio** tiene seis modalidades separadas de la lectura habitual. Directa 570 y Señales 256 trabajan en memoria y permiten guardar únicamente señales numéricas. Las otras cuatro usan una película temporal. Solo Pulpejo 162 permite guardar esa película.

* **Directa 570 · sin video** se selecciona al entrar. Centra la yema en los 13 puntos y revisa los 8 testigos. Puedes incluir el giro del teléfono y comparar la luz ambiente con una fuente continua opcional. Mantén la yema descubierta hasta dos segundos después de «Midiendo color» y sigue grabando diez segundos tras soltar. La serie exportada es sensible. La prueba no muestra un T90. Consulta la [guía de captura y el archivo 570](Directa570.md) y el [formato de color 564](Directa564.md).
* **Directa 450** sigue disponible en el selector para comparar con el MOV. Centra la yema descubierta en los 13 puntos celestes. Pulsa **Comparar captura directa**. Al terminar revisa el seguimiento de cada zona, los cambios de color que se perdieron al guardar el video y la estabilidad de la cámara. Se conserva el resumen agregado compatible con Directa 328. También se puede elegir la [calibración temporal 340](Directa334.md#calibración-temporal-340) para estudiar el simulador o la [serie por cuadro 450](Directa334.md#serie-por-cuadro-450) para comparar cambios lentos antes y después del MOV. El apartado **Señal y referencia personal 564** añade una comparación de las dos vías a partir de la misma referencia inicial. Las series son sensibles y se exportan por separado solo tras una confirmación. Consulta la [guía de captura y lectura del informe](Directa334.md).
* **Color fijo** compara 13 zonas centrales antes y después de comprimir. Centra un objeto de color, pulsa **Fijar luz y comparar**, mueve el objeto lentamente y detén la prueba. Consulta los [límites de Capilar 151](../Research/Ciclos150/captura/README.md).
* **Patrón 156** requiere el [disco de calibración](../Research/Ciclos156/captura/Patron156.html) en otra pantalla. Encúadralo de frente. Empieza a grabar antes de activar el patrón y detén la toma cuando aparezca «Fin». Compara el tiempo de cambio de color de un objeto diseñado para la prueba, sin analizar tejido. Consulta el [protocolo y las abstenciones](../Research/Ciclos156/captura/README.md).
* **Pulpejo 162** requiere una grabación autorizada. Evita caras e identificadores y mantén el teléfono vertical. Pulsa **Fijar luz y grabar par** para empezar. Este modo registra el video completo y las dos secuencias de color que recibe el lector de investigación. Al detenerte, puedes cerrar sin exportar o pulsar **Guardar copia del par…** y escoger un destino en Archivos. El archivo puede ocupar hasta 666 MB y contiene imágenes sensibles. Para mantenerlo local, elige **En mi iPhone**. Consulta el [formato y la herramienta local de comparación](../Research/Ciclos162/captura/README.md).
* **Señales 256** compara directamente siete zonas antes y después de codificar H.264 sin crear una película. Mantén el iPhone vertical y quieto. Centra el pulpejo en los cinco cuadrados blancos y orienta la falange hacia los dos amarillos. Pulsa **Fijar luz y medir señales**. Al detenerte, revisa el contraste perdido. Las zonas permanecen fijas aunque se mueva la mano. Este modo no estima T90. Si cuentas con autorización, puedes seleccionar **Guardar señales en JSON…** y elegir **En mi iPhone**. Las señales pueden contener información sensible. Consulta el [ensayo y la auditoría de Señales 256](../Research/Ciclos252/captura/README.md).

### Contrastes locales · 262

En **Señales 256**, el informe también compara el centro con los cuatro cuadrados de su alrededor y el testigo amarillo cercano con el lejano. El primero permite examinar cómo cambia el pulpejo sin restar la falange. El segundo permite revisar si las dos zonas de la falange cambian entre sí. Mantén el encuadre estable. Las marcas no se desplazan con la mano. Un cambio puede obedecer a la luz o al movimiento y no demuestra recuperación. El JSON conserva el formato 256. La [herramienta de comparación local](../Research/Ciclos258/captura/README.md) lee estos registros y permite contrastarlos con una señal externa sincronizada si existe.

### Baliza de referencia · 268

En **Señales 256**, activar **Baliza de referencia** añade un cuadrado celeste y guarda su verde antes y después de H.264. La función es opcional y está desactivada al inicio. Para probar el reloj, abre [el patrón de pantalla](../Research/Ciclos264/captura/Baliza268.html) en otro dispositivo. Al terminar usa **Comparar con referencia externa…** con el JSON de la misma secuencia. El patrón de pantalla permite comprobar la sincronización. Para comparar el color hacen falta también las siete series de un instrumento calibrado. El [protocolo 268](../Research/Ciclos264/captura/Instrumento.md) describe la disposición, la comparación local en el Mac y los límites. No se calcula T90 en esta vía.

### Error compartido · 271

En **Señales 256**, **Guardar resumen 271…** permite exportar métricas agregadas del par sin guardar imágenes ni series. Con la baliza activa se conserva también el núcleo de cada cuadrado. Al importar una referencia independiente de color se informa cuánto error persiste tras comprimir y si la correspondencia de las zonas es concluyente. Si falla la compresión en este modo, se puede guardar la secuencia directa recuperable por separado. El resumen y las señales requieren autorización y pueden ser sensibles. Consulta el [ensayo 271 y sus límites](../Research/Ciclos270/captura/README.md).

### Protección opcional del rojo · 246

Con el pulpejo descubierto, centrado y la luz estable, se puede activar **Proteger el rojo al grabar**. Si persiste el riesgo de recorte y hay suficiente verde, la cámara reduce la exposición hasta medio paso antes del bloqueo. Espera a ver «Grabando» para empezar la toma. Si no hay confirmación, repite con luz más difusa o desactiva la opción. El control es experimental y está desactivado inicialmente. Ver el [diseño y las pruebas pendientes](../Research/Ciclos246/Captura246.md).
