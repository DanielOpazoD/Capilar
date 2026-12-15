# Capilar Conteo

Prueba individual para macOS. La persona mira el vídeo y escribe cuántos segundos contó. La aplicación no mide el tiempo de respuesta. Se compara la cifra introducida con el T90 del simulador y con la predicción de Capilar 2.1.8 para la misma escena.

## Cómo participar

1. Elige **Ver el primer vídeo**. Sigue el pulpejo presionado aunque veas otros dedos o guantes.
2. Cuenta mentalmente desde que el operador empieza a retirar el dedo hasta que estimas que volvió el 90 % del color.
3. Escribe los segundos y pulsa **Intro**. Puedes utilizar coma o punto decimal. Responde cuando tengas tu estimación, incluso mientras se reproduce el vídeo. Si no puedes distinguir el cambio, deja el campo vacío y elige **Omitir**.

El vídeo siguiente se reproduce automáticamente. Hay una pausa cada diez respuestas. Puedes cerrar la aplicación y continuar más tarde. Las respuestas confirmadas quedan guardadas. Si se interrumpe una reproducción se repite esa toma. Si la reproducción ya había terminado, la app vuelve a pedir la cifra.

El recorrido tiene 11 bloques de 10 presentaciones. El informe se abre al final. El estudio usa vídeos simulados y un solo observador. Sus resultados no permiten concluir que el método sirva en pacientes o que supere a la media humana.

## Diseño y privacidad

Los detalles del [protocolo](Protocolo.md) pueden revelar pistas. Conviene leerlos después de participar. El banco contiene 100 escenas independientes y diez repeticiones para evaluar consistencia. Hay recuperaciones prolongadas en todos los bloques. No se ralentiza la reproducción. El generador aplica el mismo mínimo de amplitud del canal verde al contraste activo en todas las duraciones, incluidos destellos, y limita el parámetro de forma inferior a 1,2. La auditoría comprueba el margen posterior al T90 y la cadencia de los archivos. Describe el cambio de color a partir de tres ventanas sobre el pulpejo simulado decodificado, sin filtrar según ese resultado.

El [piloto inicial](Protocolo-inicial.md) queda separado. La versión original del código se conserva en la revisión e51cdd2. Esta aplicación utiliza otro banco, otro identificador y otro directorio. No lee ni modifica los registros de la versión anterior.

Los datos de la prueba quedan en `~/Library/Application Support/Capilar Conteo/<banco>/`. Por respuesta se guardan el identificador, el número de pases y la cifra, si se introdujo. La aplicación no guarda marcas de inicio y fin. El informe y el CSV se escriben en esa misma carpeta al terminar. No se envían datos ni se solicita cámara o micrófono. El sellado impide ver las referencias por accidente en la interfaz. Una persona con acceso al paquete podría extraerlas. No compartas el paquete ni los resultados individuales.

## Compilar y probar

Se necesitan macOS 14 o posterior, Swift, Git con el historial del motor congelado, FFmpeg y ffprobe, Python con NumPy y OpenCV. Desde la raíz del repositorio, ejecuta lo siguiente.

```sh
PYTHON=python3 bash Research/Observador/compilar.sh
bash Research/Observador/probar.sh
open build/conteo/Capilar-Conteo.app
```

La primera compilación prepara el banco en `build/conteo`, fuera de Git. Las siguientes verifican y reutilizan ese banco. Para compilar otra copia de la app sin sobrescribir la existente se puede indicar otra ruta a compilar.sh. La firma local no está notarizada. Las pruebas de integración usan referencias ficticias y una carpeta temporal.
