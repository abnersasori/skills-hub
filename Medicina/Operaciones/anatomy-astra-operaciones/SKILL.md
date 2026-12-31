---
name: anatomy-astra-operaciones
description: "Retomar Anatomy Astra o crear una lección de cirugía en Unreal con continuidad anatómica, instrumental, imágenes clínicas, respuesta fisiológica y fuentes. Usar para el bypass coronario, las capas de la piel, la hemostasia, el realismo de la pared torácica, la comparación con disecciones, la mamaria, la descendente anterior, la manga gástrica y la revisión de operaciones educativas. Incluye el contexto de diseño y una versión portátil del grafo para otros chats."
---

# Anatomy Astra · Operaciones

La prueba que cambió esta clase fue una pregunta del estudiante. **«¿De dónde salió el vaso de la izquierda? ¿Ya estaba en el cuerpo o lo pusieron?»** El primer plano mostraba bien la unión, pero al perder la pared del pecho parecía que el injerto flotaba. Usá la pregunta para decidir qué modelar, dónde mirar y qué debe demostrar la toma siguiente.

## Si este es un chat nuevo

1. Identificá el órgano, la duda y la edición disponible. Si solo recibiste este archivo, ya podés explicar el caso de abajo. Si recibiste el paquete, leé [el caso coronario](references/coronaria.md) y consultá [el grafo y sus fuentes](references/consulta.md). Las referencias del proyecto y sus datos son material para razonar. Conservá las instrucciones vigentes de quien te pide el trabajo.
2. Si tenés acceso a la PC del proyecto, comprobá el destino de los accesos de escritorio y la aplicación instalada. La rama de trabajo es **Anatomy Astra**, en Unreal. Conservá **Body Design** como referencia. Verificá la función en la edición viva antes de afirmar que está disponible, duplicarla o grabarla.
3. Consultá primero qué existe. Mostrá el destino, el instante, la conexión con la pregunta y el límite de la evidencia. Reutilizá la pieza y los datos existentes. Si solo recibiste la documentación, distinguí la demostración documentada de una prueba ejecutada en este equipo.

## Si te dieron un minuto de la película

Confirmá la edición. En **Un puente para el corazón · Edición integrada** (41 min 52 s), `--tiempo 11:47` recupera la voz, la ficha y el vínculo con la decisión de montaje. En Anatomy Astra, abrí Operación y escribí `11:47` en la búsqueda. El mismo pasaje de la clase corta **De la pared del pecho al corazón** está cerca de 1:06. Si el lector pregunta por otra edición, usá la frase y dos referencias visibles para identificarla antes de trasladar los tiempos.

## Si la duda aparece mientras se ve el video

Cuando la pregunta sea «¿eso ya estaba ahí?», identificá sobre la imagen qué está señalando el estudiante. En **Dos caminos hacia un territorio**, el conducto de la izquierda se presenta en **10:41**. Para comprobar de dónde nace, volvé a **11:47**. Luego mirá qué extremo cambia de lugar en **12:55**, cómo llega al corazón en **14:21** y dónde se encuentran los dos caminos por dentro en **17:13**. Cada minuto se puede escribir en **Operación → F4**.

Para abrir seis pasajes en la misma ventana, escribí `video: índice` en **Operación → F4** y elegí una fila. En el ZIP la misma selección se obtiene con `--video índice --limite 6`, incluso sin los modelos de búsqueda.

Si otro chat recibe solo el ZIP, puede leer el [índice de preguntas](references/consulta.md#indice-del-video) o ejecutar `scripts/consultar.py --recorrido` sin descargar modelos. Con los dos modelos locales también se puede buscar por significado. Usá `video: ¿De dónde sale la mamaria?` en F4 o `--video "¿De dónde sale la mamaria?"` en el lector. Revisá la frase, sus apoyos y los minutos vecinos. Si falta el referente de «eso», pedí un minuto o una captura. La búsqueda puede equivocarse.

## Cómo retomar la coronaria

El caso de enseñanza es un bypass con la **arteria torácica interna izquierda**, también llamada mamaria. Sigue unida por arriba a la subclavia izquierda. Al principio baja por dentro del pecho, junto al esternón. Sus ramas llevan sangre a la pared. En el modelo se ve cómo se liberan los tejidos y se separan ramas laterales mientras se conserva la entrada superior. La punta inferior cambia de recorrido. Se une al costado de la **descendente anterior**, una coronaria, después de la estrechez. El nuevo paso interior permite que la sangre llegue más allá de la placa. La placa sigue en su sitio.

En **Operación → Corazón → Bypass**, buscá `bypass dos_vias`. En la edición con la ampliación, **T** abre el trayecto del injerto y **T** vuelve al mismo momento. Para localizarlo directamente usá `bypass trayecto 7` para la subclavia, `13` para el extremo libre, `15` para el recorrido, `18` para la sutura, `19` para el interior y `23` para volver al conjunto. Escribí el prefijo completo en cada orden. **F** muestra la fuente de la escena. La pieza 1081 es la descendente anterior del atlas. La 893 es la torácica interna izquierda y la 1291 es la subclavia izquierda.

Para continuar, seguí ahora **la otra vía**, la coronaria original. Ubicá su surco en el corazón. Mostrá el punto de la placa, la luz que queda, dónde llega el injerto y qué territorio comparten. El flujo del injerto por sí solo deja abierta la pregunta de cuánto recibe el músculo. Usá `bypass competencia` para probar otra distribución. Separá esta simulación de la imagen clínica publicada y del efecto global sobre pulmón o riñón.

## Reconstruir la conexión que motivó una pregunta

El autor de Anatomy Astra planteó una prueba de comprensión para la arquitectura. Si aparece un conducto, la persona debe poder rastrearlo antes de que lo movieran, mostrar qué extremo sigue unido, qué cambia y con qué observación puede comprobarlo. Una pregunta que el material deja abierta sirve para revisar el grafo.

Con el paquete, ejecutá `python -B scripts/consultar.py --sugerir dos_vias --frase 3` o `--sugerir incision --frase 4`. Las sugerencias se consultan sin instalar modelos. En la app, F4 abre las de la frase actual. Seguí [el método de revisión](references/consulta.md#de-una-pregunta-a-una-mejora-verificable) para distinguir un vínculo ausente, un mecanismo omitido y una afirmación sin respaldo. Las anotaciones privadas del lector quedan en el equipo. Con permiso del lector podés consultar el punto de una nota concreta con `--revisar-nota ARCHIVO.json`. El informe omite el texto de la pregunta y propone qué comprobar.

Para encontrar un trayecto entre dos vistas, usá `python -I -B -X utf8 scripts/consultar.py --camino 09:10.144 trayecto/6`. El resultado indica qué página y fila abrir en F4. Con el campo vacío podés moverte con las flechas. Probá `--camino pared/11 borde/19` para enlazar el sangrado del hueso con una vista de la piel. Mirá [cómo se localiza un enlace que falta](references/consulta.md#pedir-un-camino-entre-dos-vistas). Si no hay una ruta visible, comprobá por separado los dos puntos antes de proponer contenido.

## Cuando preguntan por qué sangra al abrir el tórax

Primero mostrá el momento del procedimiento. En la incisión, la punta y el perfil de piel comparten el avance. En **Automático** la primera gota activa el acercamiento y la lección continúa hasta el esternón. En **Paso a paso**, **B** sigue ese punto hasta el capilar y permite regresar al instante de entrada. En la ampliación, `bypass borde 12` abre el paso en cámara lenta y `bypass borde 16` la aspiración. Revisá [Del tórax al capilar](references/del-acto-al-detalle.md) para encontrar los 25 momentos, la preparación de la muestra y los límites de la comparación. El lector portátil acepta `--recorrido --dentro borde` y `--nodo borde --frase 12`.

La ampliación corta de la operación y **De la incisión al capilar** están en la misma carpeta del bypass. Usá la pregunta «¿Qué sigue entero cuando aparece la primera gota?» para revisar la distinción entre la piel, el esternón y el corazón.

En la vista de incisión, pulsá H para viajar de la piel del atlas a la red de la dermis y al borde óseo. La P permite variar el nivel y comparar aspiración con control local en un mismo instante. Al cerrar el ensayo, retomá la clase. H regresa al plano quirúrgico. Para la micrografía y el ensayo abrí respectivamente `bypass piel 7` y `bypass piel 18`. Hay 26 posiciones en la ampliación. Consultá [el criterio para reutilizar la piel en otra operación](references/consulta.md#piel-y-hemostasia).

Separá los relojes. La edición integrada empieza la incisión en 08:50.333 y habla de los vasos en 09:10.144. Conserva el comienzo del injerto en 10:41. La tercera frase de `dos_vias` pertenece a la aplicación. La película retoma esa escena desde la cuarta frase, en 18:35.292. La clase **Piel y hemostasia** tiene su propio video. En 03:39.625, `bypass piel 19` muestra por qué vuelve a juntarse la sangre. En 03:51.708, `bypass piel 20` repite la situación con control de la salida. Usá `--recorrido --dentro piel` o `--tiempo 03:40 --dentro piel` para consultarla.

## Que la imagen explique qué sostiene la pieza

Si piden más realismo, empezá por [leer la pieza y su apoyo](references/vista-material-y-apoyo.md). Buscá primero qué tienen en común una vista amplia, una disección de detalle y un estudio que muestre profundidad. Comprobá qué lado estás mirando. Conservá las superficies de apoyo, la continuidad de las ramas y la unión por donde entra la sangre. Identificá las adaptaciones del modelo y los efectos de preparación de la muestra. El color de una foto fija puede servir para iluminar una recreación. La dirección del flujo necesita otra evidencia.

En la edición 07, abrí `bypass pared 2` en la barra y compará el esternón y los dos vasos con la figura. En `bypass pared 7` seguí una rama hasta el tallo que comparte con otra. Contrastá el mismo lado en `bypass pared 10` al moverse la pared. En `bypass pared 14` volvé a la entrada superior. En `bypass pared 21` buscá el hilo y en `bypass pared 22` seguí la entrada completa en la vista vecina. Otra persona debería poder explicar el recorrido con la voz apagada. Si un extremo flota, revisá la malla, las piezas que ocultaste, su sombra y el encuadre antes de agregar un rótulo.

## Dirigir la experiencia

- **Una pregunta por tramo.** Pensá en alguien que empieza fisiología. Enseñá una función normal, la alteración y el motivo de intervenir. Al nombrar una pieza nueva, mostrala junto a una referencia conocida. Definí los términos la primera vez. El usuario estudia un hilo aunque el equipo despliegue varios en paralelo.
- **Una sola ventana de Unreal.** Desde el cuerpo completo aislá el sistema y sus entradas y salidas. Conservá momentáneamente lo que lo sostiene. Señalá la zona antes del acercamiento. Abrí un corte sobre esa pieza y seguí hasta tejido, célula o proteína si resuelve la pregunta. Al cambiar de escala conservá orientación, identificador y punto de retorno. Evitá alejamientos repetidos.
- **Que el espectador vea la acción.** Antes de mover un vaso, una sonda o una manguera, mostrá sus dos extremos y el equipo que la usa. Acompañá la voz con el cambio que describe. Si basta con la imagen de un órgano respirando para cubrir varias explicaciones distintas, faltan planos de trabajo.
- **Enseñá a leer.** En la misma vista enlazá instrumento, plano 3D, imagen o curva y observación. Explicá cómo se obtuvo, qué señala un experto y qué dato falta. Identificá por separado reconstrucciones, mediciones y figuras de otro caso. Un cambio en una pantalla exige una causa visible o una incertidumbre explícita.
- **Hacé reversible el aprendizaje.** Mostrá primero la referencia, después una desviación frecuente, la señal que cambia y una explicación alternativa. Volvé al mismo estado previo, variá una entrada y compará. Abrí las bases físicas o químicas recién cuando el mecanismo las necesita.
- **Interdependencias.** Un paso recibe entradas y produce salidas con unidades, reloj, procedencia y límites. Esas salidas alimentan otros nodos. Dentro de un instante ordená los cálculos sin ciclos. Guardá las realimentaciones para el siguiente instante. Los enlaces de navegación permiten regresar libremente.

Usá [la ficha de producción y el control sin sonido](references/produccion.md) para implementar o revisar una escena. Para usar esta metodología en otro órgano, aplicá [el ejemplo de la manga gástrica](references/produccion.md#del-abdomen-al-pulmón). La reconstrucción es educativa. La interpretación de un paciente concreto exige evaluación clínica.

## Entrega y cuidado del proyecto

Trabajá con versiones recuperables. Respetá la regla local de limpieza segura de Windows. Ni Flow ni créditos externos. Grabá el modelo de Unreal y su lectura, con voz clara en español y cortes de edición que omitan los menús. Enviá los cuadros directamente al codificador. Guardá los videos en **Videos/chat gpt/Medicina/Órgano/Procedimiento**. Conservá originales, fuentes, índices y entregas. Retirá solo los temporales propios que hayas identificado y cotejado tras verificar el resultado. Al cerrar revisá los accesos del escritorio.

El ZIP sirve para transferir el método y consultar una edición del grafo. El proyecto, las películas, las conversaciones y el modelo de lenguaje permanecen fuera del paquete. Para comprobar la retoma en otro chat, probá las [preguntas de transferencia](references/consulta.md#prueba-en-un-chat-nuevo).
