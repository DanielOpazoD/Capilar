# Cómo comprobar Capilar 282–286

El [panel](Panel.html) se puede abrir sin red. El paquete contiene decisiones por video, pesos, resultados, visor, pruebas y código de la ronda. Incluye los módulos de captura y pruebas de iOS. No incluye los videos ni el repositorio completo. Para reconstruir desde las imágenes se requiere además la cadena histórica del proyecto.

## Auditoría portátil

En el directorio extraído, con Python 3.12, NumPy y aserciones habilitadas, los siguientes comandos comprueban el sello y las decisiones exportadas. Se vuelven a generar las tablas CSV y el panel. El control de versiones previas del sello solo se ejecuta desde el repositorio completo.

```sh
python3 -B sello286.py
python3 -B comparar287.py
python3 -B auditoria287.py
python3 -B deriva287.py
python3 -B examen287.py
python3 -B contraste287.py
python3 -B centinela287.py
python3 -B vigia287.py
python3 -B comprobar_luz287.py
python3 -B nube/auditar.py
python3 -B captura/auditar286.py
python3 -B captura/pruebas286.py
python3 -B informe287.py
```

Para verificar la visualización, ejecutar `node comprobar.cjs` con Chrome y playwright-core disponibles. El script contrasta cada tabla con los resultados guardados y prueba navegación, filtros y cambios de escala en tres tamaños de pantalla.

## Repetición en el repositorio

Usar una copia de trabajo independiente para conservar intactos los datos de evaluación. Desde Research/Ciclos282 cargar `. ./entorno.sh`. Se requieren las campañas indicadas en el [protocolo](Protocolo.md), las versiones previas, Python con PyTorch, NumPy, SciPy, scikit-learn y OpenCV, y el comando ffmpeg con libx264. Limitar a un hilo OMP, OpenBLAS y Accelerate por proceso. Los pasos siguientes usan programas Python salvo indicación en contrario.

1. Reproducir la selección neuronal con las instrucciones de [nube](nube/README.md). Con los pesos congelados ejecutar `perfil282.py`. La inferencia del lector completo combina las cuatro familias. Se comparan aparte en selección.
2. En una copia sin las salidas de calibración, ejecutar `calibrar285.py` y `calibrar285.py mixta 6`. Se reutilizan los modelos previos de sus respectivas rondas. La campaña 167 se excluye del ajuste de los nuevos parámetros de nivel y tiempo. Sirve para estimar las escalas del intervalo. Los últimos decimales pueden variar al cambiar de plataforma. El sello distribuido identifica los parámetros efectivamente evaluados.
3. Con los parámetros originales, ejecutar `pruebas286.py --completo`. Para una toma individual usar `lector286.py RUTA`. Si la toma es demasiado corta o no hay registro el lector se abstiene. Se trata de una herramienta experimental.
4. Preparar las películas según [banco](banco/README.md). Con los archivos de la ronda en build/ciclos282, ejecutar `preparar287.py nuevo`. Dentro de una copia de evaluación sin lecturas guardadas, ejecutar `evaluar287.py archivo` y `evaluar287.py nuevo`. Se requiere acceso a las matrices de las 45 series anteriores. Cada decisión se cierra antes de unirla a su referencia.
5. Ejecutar `comparar287.py`, `releer287.py`, `auditoria287.py`, `deriva287.py --generar`, `examen287.py --generar`, `contraste287.py`, `centinela287.py --generar`, `vigia287.py --generar`, `comprobar_luz287.py --generar` e `informe287.py`. La relectura independiente de MP4 y las dos recodificaciones requieren los videos. La prueba de deriva modifica solo copias temporales de los controles sintéticos. Los tiempos programados del estímulo no pasan al lector.
6. La [calibración externa](captura/README.md) es independiente del lector RGB. Requiere macOS, Swift, VideoToolbox y para compilar la aplicación el proyecto Xcode completo.

## Cómo leer los archivos

[Tomas.csv](Tomas.csv) conserva cada video, con o sin perfil. Una referencia vacía marca un control. Una columna de lector vacía indica abstención. El intervalo se guarda únicamente cuando 286 da una cifra. Para comparar modelos se retienen tiempos internos sin redondear al umbral de presentación de 8 s. Solo el tiempo de la columna 286 representa el resultado emitido. Las columnas de propuesta, nivel, otros relojes y probabilidades son diagnósticos. El valor 10 puede indicar falta de cruce en un reloj auxiliar. Las columnas de déficit expresan fracciones del rango simulado. El exceso integrado usa fracción multiplicada por segundos.

[Adicionales.csv](Adicionales.csv) incluye las emisiones de 286 sin cifra de 244, también en las series históricas. [Informe287.json](Informe287.json) combina las condiciones de la comparación principal y las contrapruebas adicionales de iluminación. [Resultado.json](Resultado.json) conserva los cálculos de la comparación principal. Las trayectorias de las tomas nuevas se guardan en centésimas de punto porcentual. Los gráficos son reconstrucciones de laboratorio.
