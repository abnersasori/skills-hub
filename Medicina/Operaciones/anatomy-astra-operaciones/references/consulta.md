# Llevar una clase de Anatomy Astra a otro chat

## Qué compartir

En Skills, abrí **Medicina → Operaciones → Anatomy Astra · Bypass coronario**. Usá la opción que copia los archivos de la skill, o enviá **Anatomy Astra · Operaciones y contexto.zip** completo. Conservá su estructura al extraerlo. Un asistente que solo admita texto puede leer primero `SKILL.md` y `references/coronaria.md`. Para comprobar los tiempos o las imágenes necesitará el video correspondiente o acceso a la aplicación.

El documento transmite el método. Los datos conservan una edición de las escenas, sus relaciones y el texto que respalda las decisiones. El paquete no da acceso a conversaciones, al equipo de origen ni a desarrollos posteriores. Tampoco contiene estudios identificables de un paciente, pesos de E5, un modelo generativo ni el ejecutable de Unreal. Antes de compartir fuera del equipo, revisá si querés distribuir el texto del proyecto y las referencias que contiene.

## Prueba en un chat nuevo

Abrí otro chat sin pegar la conversación anterior. Adjuntá el paquete y pedile una sola tarea por vez. Por ejemplo,

> Usá la skill de Operaciones. En «Dos caminos hacia un territorio» el vaso de la izquierda parece flotar. ¿De dónde salió? Mostrame cómo lo comprobarías con el sonido apagado. Dame el comando de la escena y una fuente.

Para evaluar la respuesta, buscá tres pruebas visibles. El estudiante debería reconocer el origen que queda fijo, identificar qué extremo cambia de recorrido y poder seguir por dentro el paso hasta la coronaria después de la estrechez. Los números de las piezas pertenecen al atlas de esta edición.

> Ahora cambiá de órgano. Seguí el gas desde el equipo hasta el abdomen. Explicá qué equipo mide cada cosa y cómo comprobarías si cambió la mecánica respiratoria.

El asistente debería mantener la relación entre la manguera, el puerto, el espacio que se abre y el diafragma. Debe diferenciar la pantalla del insuflador de la del ventilador y el dato medido de su interpretación. Probá además preguntarle si esa escena permite identificar a un paciente concreto. Tiene que reconocer que esa información falta.

## Cómo leer el grafo sin instalar nada

En `grafo.json` buscá `escenas.trayecto`. En `frases` cada fila guarda la escena, un índice desde cero y el texto pronunciado. El renglón `["trayecto",6,…]` corresponde a la séptima frase. En `clases` buscá la misma pareja para encontrar la observación, el tiempo local y las fuentes. En `destinos`, los dos primeros valores señalan la salida y los otros dos la llegada. `entidades` y `aristas` identifican las piezas y los enlaces del grafo completo. Un enlace de lectura indica adónde ir para ampliar el tema. Por sí solo no prueba una relación causal.

En `criterios.json` las citas remiten a un documento del proyecto y a una línea de la versión exportada. `casos` y `miembros` agrupan criterios relacionados. Una decisión de montaje expresa una preferencia del proyecto. Para sostener una afirmación clínica, seguí la fuente científica de la ficha y comprobá a qué caso corresponde.

## Consultas locales de solo lectura

Desde la carpeta que contiene `SKILL.md`, con Python 3.10 o posterior, probá estas órdenes. El programa devuelve JSON. No escribe ni usa internet.

```powershell
python -I -B -X utf8 scripts/consultar.py --verificar
python -I -B -X utf8 scripts/consultar.py --listar
python -I -B -X utf8 scripts/consultar.py --nodo trayecto --frase 7
python -I -B -X utf8 scripts/consultar.py --nodo dos_vias
python -I -B -X utf8 scripts/consultar.py --criterio 300
python -I -B -X utf8 scripts/consultar.py --nodo quirofano --frase 38
python -I -B -X utf8 scripts/consultar.py --parecidos trayecto --frase 7 --limite 3
```

El campo `criterios_de_edicion` incluye dos referencias elegidas por escena. En el trayecto del injerto y el quirófano cambian según la frase. El criterio 300 conduce al origen de la mamaria y el 290 separa las pantallas de los dos equipos. Consultá `--criterio` para volver por `escenas_de_edicion`. Estos enlaces pertenecen a la guía de producción y están definidos en el lector. Mantenelos diferenciados de las 3.251 relaciones de origen, de la similitud numérica y de las fuentes clínicas.

Al usar el programa, contá las frases desde **1**. La ficha contiene el tiempo de su clase de origen. En una película remontada, buscá el capítulo y los subtítulos de esa edición. En los tramos con salto por frase, copiá el campo `comando` a la barra de Anatomy Astra. En otros destinos, entrá a la escena y seguí la frase indicada.

`--parecidos` compara por coseno el vector de una frase ya escrita con los demás pasajes. Puede funcionar sin el codificador porque los vectores se calcularon al publicar esta edición. La primera coincidencia puede ser una referencia vecina. Leé la frase y comprobá el destino.

## Preguntas nuevas con el modelo local

En la PC de producción podés usar el motor de búsqueda que ya acompaña a Anatomy Astra. En otra PC necesitás Python con `numpy`, `onnxruntime`, `tokenizers` y el **mismo** codificador de la edición. Podés indicar su carpeta con `--modelo`. El lector compara las huellas de `pesos.onnx` y `tokenizer.json` antes de usarlos.

```powershell
$motor = Join-Path $HOME 'Documents/Anatomy Astra/Coordinacion/motor/python.exe'
& $motor -I -B -X utf8 scripts/consultar.py --pregunta "¿De dónde sale la mamaria?" --dentro trayecto
& $motor -I -B -X utf8 scripts/consultar.py --pregunta "¿Cómo muestro lo que sostiene el vaso?" --ambito criterio
```

La búsqueda usa **intfloat/multilingual-e5-small**, vectores de 384 dimensiones cuantificados a 8 bits. `pasajes.json` asocia los vectores de `../assets/e5.json` con sus pasajes. Las huellas de los datos están en `../assets/huellas.json`. El paquete reúne 3.492 vectores, 51 escenas, 561 frases, 1.302 entidades, 3.251 relaciones, 168 destinos entre frases y 372 citas del proyecto. Los resultados recuperan contexto para razonar. El coseno no equivale a probabilidad de acierto ni a certeza médica. Una pregunta ajena también puede producir vecinos. Si la cita no responde, explicá qué falta.

## Dónde vive la versión de producción

En la solución de Anatomy Astra, `Coordinacion/CardioGrafo/bypass.sqlite3` contiene el recorrido de Operación, `Guiones/criterios/autor.sqlite3` conserva criterios del proyecto y `Coordinacion/busqueda` aloja el codificador. La aplicación combina las consultas con su estado de navegación. Esta exportación conserva los datos necesarios para consultar los pasajes incluidos, con una búsqueda más simple. Nunca reemplaces las bases originales por los JSON del paquete.

Al ampliar una clase, registrá el identificador de la pieza, la frase, la fuente, el límite de lo que demuestra y el enlace de regreso. Volvé a calcular los vectores de los pasajes modificados, verificá los extremos de cada relación y publicá otra edición comprobada. No mezcles vectores de modelos distintos aunque tengan la misma dimensión.

