# Llevar una clase de Anatomy Astra a otro chat

**Ediciones de vídeo.** Si tenés la película de 45:10, usá el [índice por plano](planos-y-tiempos.md) y `--tiempo 21:44 --edicion completa`. Con la clase de 05:01 usá `--tiempo 04:51 --edicion pared`. Si omitís la edición, el lector muestra primero los montajes posibles y etiqueta el detalle histórico de 41:52. Seleccioná el título antes de usar el resultado. Las citas 416 a 431 enlazan [la orientación del paciente](vista-orientacion-y-lateralidad.md) con los planos de la clase.

## Reconocer la pared y el injerto en la edición 07

La clase **Las arterias de la pared torácica** tiene un reloj propio. `pared/7` es su séptima frase. En la barra de Anatomy Astra escribí `bypass pared 7`. El gráfico de la izquierda muestra el modelo. La derecha conserva la imagen de referencia o sigue otro ángulo del mismo modelo. Para identificar cada una, revisá el título, el crédito y el método. En una disección se puede seguir la forma de una rama y en el modelo se puede cambiar el ángulo para ver cómo queda apoyada. La foto y la malla pertenecen a fuentes distintas.

Leé [cómo pasar de una pieza al modelo](vista-material-y-apoyo.md). Los criterios 401 a 415 enlazan la petición de mejores gráficos con pruebas concretas. Para distinguir detalle real de una coincidencia de color, seguí un punto anatómico y sus vecinos durante la apertura. Para volver a explicar la misma unión desde el principio usá la ruta de la pared al origen y al corazón.

```sh
python -B scripts/consultar.py --verificar
python -B scripts/consultar.py --recorrido --dentro pared
python -B scripts/consultar.py --nodo pared --frase 7
python -B scripts/consultar.py --dentro pared --tiempo 03:03
python -B scripts/consultar.py --camino pared/2 pared/7 pared/14 pared/21 pared/22
python -B scripts/consultar.py --parecidos pared --frase 7 --limite 4
```

El lector resuelve las rutas y los vecinos incluidos sin conectarse. La salida de `--nodo` distingue geometría, función y material de referencia. Una búsqueda con palabras nuevas sí requiere el codificador descrito más abajo. Los 22 planos, 180 pasajes y 110 relaciones de esta clase se encuentran en `references/pared.json` y `assets/e5_pared.json`. El ZIP permite consultar el montaje sin incluir los medios. Para revisar el movimiento en la pantalla pedí el video o la aplicación.

## Encontrar la ampliación en la edición 06

Para llevar el método a otro proyecto, consultá los criterios que acompañan cada frase. En el ejemplo de la foto, la frase 8 enlaza la procedencia de la lámina y la diferencia entre observación y simulación. La frase 14 explica cómo compartir el instante entre el instrumento y el detalle. La 25 conserva el punto de retorno. Los criterios 385 a 400 incluyen una prueba sin narración y otro ejemplo con la válvula de una bomba de agua. Los 384 identificadores anteriores conservan su fuente y línea.

Si la pregunta es por el momento en que sangra la piel, ubicá la [marca de la incisión](del-acto-al-detalle.md). En el modo automático de la aplicación el giro comienza tras la segunda frase de la incisión. El cuarto plano de la ampliación recupera el estado de la herida. En la película publicada anteriormente, la explicación de los vasos empieza en 09:10.144. Las marcas con fracción conservan el instante exacto. Las que se escriben en segundos enteros usan el redondeo de los rótulos.

```text
python -I -B -X utf8 scripts/consultar.py --camino 09:10.144 borde/12
python -I -B -X utf8 scripts/consultar.py --tiempo 01:14 --dentro borde
python -I -B -X utf8 scripts/consultar.py --nodo borde --frase 16
```

El primer comando busca el camino por F4. El segundo muestra cómo se lee la fotografía. El tercero identifica el aspirador y el recipiente. Los destinos se cuentan desde uno. La clase usa `references/borde.json` y `assets/e5_borde.json` en la misma revisión de E5. Las consultas exactas no cargan pesos. Para lenguaje libre, usá el modelo indicado más abajo.

## Qué compartir

En Skills, abrí **Medicina → Operaciones → Anatomy Astra · Bypass coronario**. Usá la opción que copia los archivos de la skill, o enviá **Anatomy Astra · Operaciones y contexto.zip** completo. Conservá su estructura al extraerlo. Un asistente que solo admita texto puede leer primero `SKILL.md` y `references/coronaria.md`. El índice trae los tiempos del montaje integrado. Para comprobar lo visible o audible en un fotograma se necesita el video o acceso a la aplicación.

El documento transmite el método. Los datos conservan una edición de las escenas, sus relaciones y el texto que respalda las decisiones. El paquete no da acceso a conversaciones, al equipo de origen ni a desarrollos posteriores. Tampoco contiene estudios identificables de un paciente, pesos de E5, un modelo generativo ni el ejecutable de Unreal. Antes de compartir fuera del equipo, revisá si querés distribuir el texto del proyecto y las referencias que contiene.

## Prueba en un chat nuevo

Abrí otro chat sin pegar la conversación anterior. Adjuntá el paquete y pedile una sola tarea por vez. Por ejemplo,

> Usá la skill de Operaciones. En «Dos caminos hacia un territorio» el vaso de la izquierda parece flotar. ¿De dónde salió? Mostrame cómo lo comprobarías con el sonido apagado. Dame el comando de la escena y una fuente.

Para evaluar la respuesta, buscá tres pruebas visibles. El estudiante debería reconocer el origen que queda fijo, identificar qué extremo cambia de recorrido y poder seguir por dentro el paso hasta la coronaria después de la estrechez. Los números de las piezas pertenecen al atlas de esta edición.

> Ahora cambiá de órgano. Seguí el gas desde el equipo hasta el abdomen. Explicá qué equipo mide cada cosa y cómo comprobarías si cambió la mecánica respiratoria.

El asistente debería mantener la relación entre la manguera, el puerto, el espacio que se abre y el diafragma. Debe diferenciar la pantalla del insuflador de la del ventilador y el dato medido de su interpretación. Probá además preguntarle si esa escena permite identificar a un paciente concreto. Tiene que reconocer que esa información falta.

## Cómo leer el grafo sin instalar nada

En `grafo.json` buscá `escenas.trayecto`. En `frases` cada fila guarda la escena, un índice desde cero y el texto pronunciado. El renglón `["trayecto",6,…]` corresponde a la séptima frase. En `clases` buscá la misma pareja para encontrar la observación, el tiempo local y las fuentes. En `destinos`, los dos primeros valores señalan la salida y los otros dos la llegada. `entidades` y `aristas` identifican las piezas y los enlaces del grafo completo. Un enlace de lectura indica adónde ir para ampliar el tema. Por sí solo no prueba una relación causal.

En `grafo.json` la tabla `edicion.entradas` relaciona las 332 frases de los 45 capítulos de **Un puente para el corazón · Edición integrada** con la aplicación. Cada fila guarda milisegundos desde el comienzo, escena, índice de frase desde cero y capítulo desde uno. El tiempo de la ficha de clase sigue siendo local. Para encontrar la misma explicación en la película usá `edicion_integrada.desde`. Si el valor de `edicion_integrada` es nulo, esa frase o escena queda fuera de ese montaje.

En `criterios.json` las citas remiten a un documento del proyecto y a una línea de la versión exportada. `casos` y `miembros` agrupan criterios relacionados. Una decisión de montaje expresa una preferencia del proyecto. Para sostener una afirmación clínica, seguí la fuente científica de la ficha y comprobá a qué caso corresponde.

## Consultas locales de solo lectura

Desde la carpeta que contiene `SKILL.md`, con Python 3.10 o posterior, probá estas órdenes. El programa devuelve JSON. No escribe ni usa internet.

```powershell
python -I -B -X utf8 scripts/consultar.py --verificar
python -I -B -X utf8 scripts/consultar.py --tiempo 11:47
python -I -B -X utf8 scripts/consultar.py --listar
python -I -B -X utf8 scripts/consultar.py --nodo trayecto --frase 7
python -I -B -X utf8 scripts/consultar.py --nodo dos_vias
python -I -B -X utf8 scripts/consultar.py --criterio 300
python -I -B -X utf8 scripts/consultar.py --nodo quirofano --frase 38
python -I -B -X utf8 scripts/consultar.py --parecidos trayecto --frase 7 --limite 3
```

La orden `--tiempo` acepta marcas de la guía redondeadas al segundo. Para elegir el instante preciso, escribí también los milisegundos. El valor `edicion_integrada.abrir` es el comando para volver a la frase en Unreal. En la búsqueda de Operación alcanza con escribir el tiempo. El salto ubica el comienzo de la frase completa.

El campo `criterios_de_edicion` incluye dos referencias elegidas por escena. En el trayecto del injerto y el quirófano cambian según la frase. El criterio 300 conduce al origen de la mamaria y el 290 separa las pantallas de los dos equipos. Consultá `--criterio` para volver por `escenas_de_edicion`. Estos enlaces pertenecen a la guía de producción y están definidos en el lector. Mantenelos diferenciados de las 3.337 relaciones del grafo, de la similitud numérica y de las fuentes clínicas.

Al usar el programa, contá las frases desde **1**. La ficha contiene el tiempo de su clase de origen. En una película remontada, buscá el capítulo y los subtítulos de esa edición. En los tramos con salto por frase, copiá el campo `comando` a la barra de Anatomy Astra. En otros destinos, entrá a la escena y seguí la frase indicada.

`--parecidos` compara por coseno el vector de una frase ya escrita con los demás pasajes. Puede funcionar sin el codificador porque los vectores se calcularon al publicar esta edición. La primera coincidencia puede ser una referencia vecina. Leé la frase y comprobá el destino.

## Preguntas nuevas con el modelo local

En la PC de producción podés usar el motor de búsqueda que ya acompaña a Anatomy Astra. En otra PC necesitás Python con `numpy`, `onnxruntime`, `tokenizers` y el **mismo** codificador de la edición. Podés indicar su carpeta con `--modelo`. El lector compara las huellas de `pesos.onnx` y `tokenizer.json` antes de usarlos.

```powershell
$motor = Join-Path $HOME 'Documents/Anatomy Astra/Coordinacion/motor/python.exe'
& $motor -I -B -X utf8 scripts/consultar.py --pregunta "¿De dónde sale la mamaria?" --dentro trayecto
& $motor -I -B -X utf8 scripts/consultar.py --pregunta "¿Cómo muestro lo que sostiene el vaso?" --ambito criterio
```

La búsqueda usa **intfloat/multilingual-e5-small**, vectores de 384 dimensiones cuantificados a 8 bits. `pasajes.json` asocia los vectores de `../assets/e5.json` con sus pasajes. Las huellas de los datos están en `../assets/huellas.json`. El paquete reúne 4011 vectores de pasajes y criterios. Incluye 3706 de la base, 125 del capítulo de la incisión y 180 de la pared. Hay otros 409 vectores de preguntas y observación. De las 252 preguntas de aula, 205 tienen un vector propio de consulta y 47 aprovechan pasajes indexados de sus escenas. Las 54 escenas abarcan 634 frases, 1378 entidades, 3572 relaciones, 456 destinos entre frases y 431 citas del proyecto. Los resultados recuperan contexto para razonar. El coseno no equivale a probabilidad de acierto ni a certeza médica. Una pregunta ajena también puede producir vecinos. Si la cita no responde, explicá qué falta.

<a id="indice-del-video"></a>
## Índice del video

Cada tiempo de esta tabla señala un segundo en el que ya se oye la frase. Escribilo en **Operación → F4**. Para oírla desde su inicio exacto usá la marca con milisegundos de `edicion_integrada.desde`. Si recibís el ZIP sin el modelo, buscá aquí la duda más cercana y leé el texto completo con `--tiempo`.

| Minuto | Qué buscar | Escena y frase |
|:--|:--|:--|
| 01:49 | La respiración en quirófano | preparacion · 2 |
| 02:43 | Por dónde va el aire | via · 3 |
| 02:50 | El tubo que va al estómago | via · 4 |
| 03:24 | La sonda del esófago | sonda · 2 |
| 08:51 | Acceso a través de la piel | incision · 1 |
| 09:19 | La capa que sigue protegiendo | incision · 5 |
| 10:41 | ¿Vaso propio o tubo añadido? | trayecto · 1 |
| 10:54 | La coronaria de origen | trayecto · 2 |
| 11:04 | La zona estrecha | trayecto · 3 |
| 11:16 | ¿Por qué un desvío? | trayecto · 4 |
| 11:25 | Una mirada desde dentro | trayecto · 5 |
| 11:36 | Un vaso al lado del esternón | trayecto · 6 |
| 11:47 | El origen fijo bajo la clavícula | trayecto · 7 |
| 12:00 | Lo que irrigaba antes | trayecto · 8 |
| 12:11 | Los tejidos que la sostienen | trayecto · 9 |
| 12:22 | Los dos cierres | trayecto · 10 |
| 12:33 | El corte en la ramita | trayecto · 11 |
| 12:44 | El extremo inferior | trayecto · 12 |
| 12:55 | La punta libre | trayecto · 13 |
| 13:49 | El pecho y el corazón | trayecto · 14 |
| 14:21 | El camino de la arteria | trayecto · 15 |
| 14:35 | Al otro lado del obstáculo | trayecto · 16 |
| 16:34 | Las dos aberturas | trayecto · 17 |
| 16:45 | Qué une el hilo | trayecto · 18 |
| 17:07 | El instrumento de la aguja | union · 2 |
| 17:13 | Por dentro de la unión | trayecto · 19 |
| 17:32 | Extremo con costado | union · 5 |
| 17:49 | La ruta dorada | trayecto · 20 |
| 18:00 | El color de cada camino | trayecto · 21 |
| 18:12 | La salida compartida | trayecto · 22 |
| 18:23 | Del origen a la salida | trayecto · 23 |
| 18:41 | Cuando una vía aporta más | dos_vias · 5 |
| 18:54 | La suma de los aportes | dos_vias · 7 |
| 19:12 | El sensor por fuera | sensor · 3 |
| 19:27 | El tiempo de tránsito | sensor · 5 |
| 19:36 | Cuánto pasa por minuto | sensor · 6 |
| 20:22 | La calidad del registro | registro · 5 |
| 22:31 | Una media negativa | origen · 5 |
| 22:37 | El territorio sigue recibiendo | origen · 6 |
| 22:49 | La curva que queda guardada | origen · 8 |
| 30:14 | La imagen publicada | control · 6 |
| 41:20 | Recuperar el movimiento | recuperacion · 3 |
| 41:35 | El problema que queda | recuperacion · 5 |

Los minutos corresponden a **Un puente para el corazón · Edición integrada**. Los dos puntos de entrada más útiles si aparece un vaso sin contexto son **10:41** para identificarlo y **11:47** para localizar su origen. Confirmá la posición del esternón y seguí con la vista el mismo extremo mientras cambia la cámara.

```powershell
python -I -B -X utf8 scripts/consultar.py --video índice --limite 6
python -I -B -X utf8 scripts/consultar.py --recorrido
python -I -B -X utf8 scripts/consultar.py --recorrido --dentro trayecto
python -I -B -X utf8 scripts/consultar.py --tiempo 11:47
```

Para contrastar una pregunta nueva con el video, el lector busca entre las 332 voces y 82 preguntas de ejemplo asociadas a 43 momentos. Un segundo modelo, **cross-encoder/mmarco-mMiniLMv2-L12-H384-v1**, contrasta la consulta con el título, la observación de la ficha de trayecto si existe y el texto pronunciado. El campo `recorrido` sugiere otros minutos para seguir la misma pieza. Los vínculos son propuestas de lectura. Comprobá el pasaje antes de decir que una tarea ya está hecha. Si el resultado no alcanza, usá los minutos de la tabla.

```powershell
$motor = Join-Path $HOME 'Documents/Anatomy Astra/Coordinacion/motor/python.exe'
& $motor -I -B -X utf8 scripts/consultar.py --video "¿De dónde sale la mamaria?" --limite 1
```

El lector espera el modelo E5 en `Coordinacion/busqueda` y el comparador en `Coordinacion/cruce`. Si indicás otra carpeta con `--modelo`, la carpeta `cruce` debe estar junto a la del codificador. El paquete incluye las representaciones numéricas y las huellas que verifican los modelos. Los pesos de ambos se conservan en el equipo de producción. El comando de video también acepta la forma `--pregunta "video: ¿De dónde sale la mamaria?"`.

## Dónde vive la versión de producción

En la solución de Anatomy Astra, `Coordinacion/CardioGrafo/bypass.sqlite3` contiene el recorrido de Operación, `Guiones/criterios/autor.sqlite3` conserva criterios del proyecto y `Coordinacion/busqueda` aloja el codificador. La aplicación combina las consultas con su estado de navegación. Esta exportación conserva los datos necesarios para consultar los pasajes incluidos, con una búsqueda más simple. Nunca reemplaces las bases originales por los JSON del paquete.

Al ampliar una clase, registrá el identificador de la pieza, la frase, la fuente, el límite de lo que demuestra y el enlace de regreso. Volvé a calcular los vectores de los pasajes modificados, verificá los extremos de cada relación y publicá otra edición comprobada. No mezcles vectores de modelos distintos aunque tengan la misma dimensión.



## Piel y hemostasia

La ampliación **Piel y hemostasia** responde a la pregunta de quien mira el bypass por primera vez. Si la piel tiene vasos, ¿por qué abrir el pecho no causa necesariamente una pérdida de sangre incontrolable?

- Empezá en la piel 2247 del tórax, seguí el eje del esternón y distinguí el xifoides del diafragma. Volvé a la marca antes del aumento. La sección celular se genera en un marco local. Es una interpretación del tejido. El atlas no contiene esas células individuales.
- Conservá el orden exterior, epidermis, dermis e hipodermis. El tejido subcutáneo se identifica aparte. Un capilar se aproxima a la capa basal desde la dermis y regresa sin cruzarla. Mostrá cómo un vaso abierto produce una salida y por qué la epidermis por sí sola no aporta sangre.
- Poné junto al corte la [figura 1a de Linares-Gonzalez y cols.](https://doi.org/10.3390/life11101033). La tinción es hematoxilina y eosina. La región corporal no se especifica. La escala de referencia del modelo procede de la [tabla 3 de Wang y cols.](https://qims.amegroups.org/article/view/137923/html). Son grupos distintos. El color de la preparación, el eco y la geometría tienen orígenes diferentes.
- Representá dentro de la pared de la arteriola la contracción, la adhesión de plaquetas y la red de fibrina. Aclarale al estudiante que esas respuestas se solapan. La compresión y la aspiración actúan de formas diferentes.
- Mantené el mismo reloj y la misma abertura al comparar A y B. Un balance local distingue la cantidad que salió, la que permanece y la que se retiró. El aspirador solo retira líquido en el ensayo A. Al volver a mirar puede seguir entrando sangre. En B se representa además el control de la fuente. No uses las unidades del ejemplo como mililitros o indicaciones para intervenir.
- El borde óseo tiene su propia irrigación y puede rezumar. Abrir el esternón deja por debajo el pericardio. Una hemorragia grave sigue siendo posible. La escena explica el mecanismo sin representar un protocolo clínico.

| Pregunta | Destino en F4 |
|---|---|
| ¿Dónde queda el diafragma? | `bypass piel 2` |
| ¿Cómo se nutre la epidermis? | `bypass piel 6` |
| ¿Qué veo en la lámina? | `bypass piel 7` |
| ¿Cuándo aparece la primera gota? | `bypass piel 11` |
| ¿Qué hacen las plaquetas y la fibrina? | `bypass piel 15` |
| ¿Por qué vuelve a llenarse? | `bypass piel 19` |
| ¿Qué cambia cuando se controla la fuente? | `bypass piel 20` |
| ¿Cómo puede sangrar un hueso? | `bypass piel 22` |

El índice portátil se consulta con `python -B scripts/consultar.py --nodo piel --frase 19`. El archivo de la nueva clase es independiente de la edición integrada de 41 minutos. Las marcas de la película anterior permanecen intactas. Para reutilizar el mecanismo en otra región, cambiá la ubicación anatómica, los vecinos, las capas y su evidencia. No generalices las medidas del tórax.


## De una pregunta a una mejora verificable

**Criterio del autor de Anatomy Astra.** Cuando sobra información, una buena pregunta puede revelar el paso que hace falta conectar. Empezá por reconstruir qué veía la persona antes de preguntar. Anotá la escena, la región, la posición, la variable modificada, qué acababa de ocurrir y qué esperaba observar. La frase «¿por qué vuelve a llenarse?» cambia de sentido si estamos mirando un ventrículo o una herida.

1. **Buscá lo que ya hay.** En la app, F4 conserva el punto. Las flechas seleccionan, Tab completa y «Ver en 3D» abre el destino. Para una consulta libre, pulsá Intro sin aceptar ninguna propuesta. Para comprobar una idea de desarrollo, usá «Comprobar propuesta». Si la coincidencia es solo temática, leé la voz y las fuentes antes de decidir.
2. **Delimitá la falta.** Si ambas escenas existen, agregá el vínculo y la razón para pasar de una a otra. Si la voz nombra un mecanismo que la imagen omite, mostrá la transformación sobre la misma pieza. Si falta evidencia, indicá la observación que haría falta para distinguir las explicaciones. Comprobá las fuentes antes de incorporar una afirmación.
3. **Registrá qué se mantiene y qué cambia.** Describí qué entra y qué sale de cada paso, unidades y tiempo, la estructura que lo sostiene y el instrumento que permite observarlo. Las dependencias del cálculo deben poder evaluarse por orden dentro de un instante. Representá la realimentación con el estado del instante anterior. El grafo de estudio sí admite viajes de ida y vuelta.
4. **Volvé a la pregunta inicial.** Abrí la escena sin sonido. Pedile a alguien que señale el origen, el cambio y la señal que verifica el resultado. Repetí la pregunta con otras palabras y desde una vista en la que tendría otro sentido. Volvé al punto de partida. Una ruta queda verificada cuando conduce a una explicación que se ve y se puede comprobar.
5. **Conservá la duda hasta resolverla.** En F4, «Esto no responde mi duda» abre tres motivos. Elegir uno guarda la nota con la frase y el punto de observación. «Mis dudas» permite retomar, consultar el índice actualizado, marcar resuelta o reabrir. En el laboratorio de piel se recuperan además la condición A o B, la profundidad y el reloj. Para otras vistas se conserva la escena y su posición de lectura, sin prometer restaurar todos los controles de cada simulador.

### Tres comprobaciones que otro chat puede repetir

| Dónde se detuvo el lector | Pregunta | Qué tendría que poder señalar |
|---|---|---|
| Dos caminos, tercera frase | ¿El vaso de la izquierda ya existía? | Seguir la torácica interna desde la pared. Señalar su origen conservado, el extremo liberado y la unión más allá de la estrechez. |
| Incisión, cuarta frase | ¿Por qué no se desangra al abrir el pecho? | Reconocer que sí puede sangrar. Localizar un vaso dérmico, explicar la respuesta del cuerpo y distinguir el control por el equipo de la aspiración y el sangrado óseo. |
| Piel, frase 18 | ¿Por qué vuelve a llenarse? | Mostrar el ensayo A después de retirar el aspirador. Comparar la misma abertura y el mismo reloj en B. Una vista limpia, por sí sola, deja la duda abierta. |

Ejemplos portátiles con Python y la biblioteca estándar, desde la carpeta de esta skill.

```powershell
python -B scripts/consultar.py --verificar
python -B scripts/consultar.py --sugerir dos_vias --frase 3
python -B scripts/consultar.py --sugerir incision --frase 4
python -B scripts/consultar.py --sugerir piel --frase 18
python -B scripts/consultar.py --nodo piel --frase 19
```

En la salida, **guia** indica una decisión sobre el orden docente, **enlace** una relación del grafo, **vecino** la proximidad en el recorrido, **actual** el propio paso y **afinidad** una semejanza calculada. Ninguna de ellas demuestra por sí sola causalidad médica. Las preguntas del aula tienen embeddings E5 de 384 componentes. El paquete lleva los vectores y los destinos. La codificación de una consulta libre necesita los pesos locales mencionados en esta guía.

### Qué se comparte

El ZIP incluye la skill, los enlaces, las referencias, los textos de las vistas, las preguntas editoriales y sus vectores. Las notas que el lector decide guardar residen en la subcarpeta `Preguntas/Operacion` de los datos guardados de Unreal para esa instalación. No llevan nombres de pacientes ni datos clínicos de forma predeterminada. No transcribas información personal en las pruebas. No distribuyas las notas del lector ni conviertas sus hipótesis en hechos. Incorporá únicamente preguntas generalizadas y respuestas sustentadas, con validación de sus destinos. Esta revisión mejora el material del atlas sin reentrenar el modelo.


### Del reloj del video al punto del modelo

La edición integrada y la clase de piel son archivos diferentes. Para recuperar la pregunta, el pasaje, su soporte y el punto de vuelta desde el archivo que estás viendo, ejecutá desde la carpeta de la skill

```powershell
python -B scripts/consultar.py --tiempo 09:10.144
python -B scripts/consultar.py --recorrido --dentro piel
python -B scripts/consultar.py --tiempo 03:39.625 --dentro piel
python -B scripts/consultar.py --tiempo 03:51.708 --dentro piel
```

En la edición integrada, la primera consulta ubica la incisión. En la clase separada, las dos últimas recuperan el antes y la repetición. Consultá `medio` para elegir el archivo. `edicion_integrada` queda vacío en las frases que no forman parte del montaje de 41 minutos. El ZIP lleva el reloj y las referencias, los videos se guardan en la carpeta del procedimiento.


### Volver a un punto de Mis dudas

Si el lector elige una anotación de Operación para estudiarla en su equipo, podés pasar **un único archivo** al lector portátil con `python -B scripts/consultar.py --revisar-nota "ruta de la nota.json"`. No cargues una carpeta de notas en un chat. Este modo acepta el JSON de formato 1 de Unreal. Solo devuelve la posición de estudio, el tipo de falta, el estado, los parámetros didácticos del ensayo y rutas editoriales del banco. El título privado, el identificador, la fecha y el texto de la pregunta quedan fuera del informe.

1. Confirmá la versión del banco y el origen con la persona. Una huella distinta exige volver a identificar la frase antes de usarla.
2. Abrí la sugerencia a la que apunta la duda. Si el origen es un ensayo, mantené el mismo instante y profundidad al comparar A y B. El reloj del video señala dónde se interrumpió la clase, no el instante del ensayo.
3. Según lo que falta, verificá si se puede **seguir** la misma pieza, **explicar** el cambio visible o **respaldar** la afirmación con una fuente. Describí el resultado con palabras generales.
4. Probá la explicación nueva desde el mismo punto. Solo quien formuló la duda puede decidir si quiere marcarla como resuelta. Las sugerencias de este informe provienen de la posición guardada. Para interpretar el texto usá la consulta local de F4.


### La pregunta antes de conocer el nombre

En la vista de la piel, alguien puede conocer el color del borde sin saber qué es una epidermis. En un vaso puede reconocer la punta que se movió sin conocer el nombre de la arteria. En F4 las propuestas iniciales se eligen por el punto de observación. Una pregunta libre usa además los modelos del equipo. Evitá dar por resuelta una duda por el solo hecho de que el índice devolvió una escena.

La salida de `--sugerir` incluye hasta cuatro destinos por omisión. Cuando existen detalles descritos por el estudiante, `preguntas_sobre_lo_visible` muestra ejemplos editoriales. En una consulta libre acotada con `--dentro piel`, el lector portátil también compara el vector nuevo con las preguntas de observación de esa escena. En el resultado, `campo` distingue si la pista procede de una observación, una voz o una ficha. Las clasificaciones de la aplicación y del lector portátil pueden diferir porque el lector portátil usa la similitud de vectores y la aplicación vuelve a comparar los textos con el contexto.

Para recuperar cómo se ideó la prueba, consultá los criterios 373 a 384 con `--criterio`. Contienen el método del autor, el vaso que parecía flotar, la incisión y el modo de conservar una duda sin confundir una observación con un diagnóstico.


## Pedir un camino entre dos vistas

La duda que motivó este método fue si el vaso que aparece junto al corazón estaba en el cuerpo o era un tubo añadido. Una ficha de la unión daba por entendido el origen. Para comprobar la conexión, partí de la escena en la que alguien se perdió y seguí las preguntas que la aplicación ofrece ahí.

En el paquete descomprimido, estos ejemplos usan únicamente la biblioteca estándar de Python. Funcionan sin acceso al PC de origen, sin instalar los modelos de lenguaje y sin datos personales.

```powershell
python -I -B -X utf8 scripts/consultar.py --camino 09:10.144 trayecto/6
python -I -B -X utf8 scripts/consultar.py --camino incision/4 piel/11 piel/15 piel/16 heparina/1
python -I -B -X utf8 scripts/consultar.py --camino piel@03:40 piel/20 piel/21
```

En la primera consulta, el usuario está en el momento en que se habla de los vasos que pueden sangrar. En Unreal, usá `bypass 09:10.144`. Pausá en esa frase. Abrí **F4** y dejá vacío el campo. Después de cada salto, mantené la nueva frase en pausa y volvé a abrir **F4**. Elegí **Ver en 3D** al lado de la pregunta. Leé la página y contá las filas desde arriba. En `--camino pared/11 borde/19`, por ejemplo, abrí `bypass pared 11`. Pausá, abrí F4, dejá el campo vacío y pulsá la flecha derecha una vez. En la página 2, fila 2, elegí **Ver en 3D** para observar otra fuente de sangrado. En F4 podés regresar al punto anterior. Una afinidad propone una comparación y no establece que la sangre tenga la misma procedencia. Confirmá el texto antes de avanzar. Las preguntas se ordenan de otra manera si escribís.

| Mirás | Fila | Pregunta que elegís | Al llegar |
|---|---:|---|---|
| Incisión | 4 | ¿Cómo puede sangrar el hueso del esternón? | Reconocé los espacios con vasos dentro del borde óseo. |
| Borde del esternón | 3 | ¿Qué arterias pasan a cada lado del esternón? | Volvé al conjunto de la pared torácica. Ubicá las dos arterias respecto del centro. |
| Arterias de la pared | 2 | ¿La mamaria ya estaba ahí o se añadió un tubo? | Identificá la torácica interna izquierda detrás de los cartílagos. Seguí mirando para ver qué extremo cambia de destino. |

La segunda consulta impone puntos intermedios. Es útil cuando se quiere pasar de la primera gota a la heparina por las plaquetas y la fibrina, sin saltarse el mecanismo. Al llegar a la escena de heparina, dejá avanzar la narración para observar cómo se estudia el efecto. Los pasos de la lista indican material para estudiar. No prescriben administrar un fármaco para una herida.

La tercera consulta sale de la clase de piel en 03:40. El prefijo `piel@` distingue su reloj del de la operación. Un punto de la forma `escena/3` indica la tercera frase visible, aunque la base interna guarde un índice que empieza en cero. El campo `abrir` da el comando de la aplicación. Si `avanzar_hasta` es mayor que `frase_al_abrir`, pasá a la frase indicada antes de abrir F4.

Para ver el destino directamente, consultá `acceso_por_texto`. En `--camino piel@03:40 dos_vias/3` las preguntas de todas las páginas dejan sin conectar ese destino. En F4, pegá **¿Qué sigue aportando la coronaria original?** con **Ctrl+V**. Abrí **Ver en 3D** en esa fila y escuchá dos frases más hasta reconocer el origen de los puntos turquesa. Si estás comparando los ensayos A y B, usá **P** para regresar a la narración antes de seguir una marca del video.

### Qué significa el resultado

- **conectado**. Cada pregunta aparece en una página de la vista anterior. Se devuelven el número de página, la flecha, las pulsaciones para llegar, la fila, el motivo, el texto que se escucha al llegar y las fuentes disponibles. El cálculo minimiza la suma de aperturas de F4, movimientos de página y pulsaciones de **Ver en 3D** entre cada par de puntos. Evaluá si el alumno necesita más pasos para comprender el mecanismo.
- **ya_en_el_destino**. La marca del video y la frase de la aplicación corresponden al mismo punto, o se indicó el mismo lugar dos veces.
- **sin_ruta_visible**. Ambos puntos existen, pero alguna parte del itinerario no se puede completar con las sugerencias disponibles. Mirá `interrupcion` para conocer los dos extremos y las preguntas que sí se ofrecen. Buscá la frase, la fuente o una vía alternativa antes de proponer un enlace nuevo. Puede ser una limitación de navegación. El resultado por sí solo no prueba que falte una explicación.

El cálculo sigue el grafo dirigido de preguntas que se ve con el buscador vacío. No cuenta como atajo el avance automático, escribir una consulta, retroceder o elegir un menú distinto. Un salto entre dos lugares no acredita una dependencia fisiológica. El grafo de cálculo requiere verificar la variable y la dependencia por separado.

