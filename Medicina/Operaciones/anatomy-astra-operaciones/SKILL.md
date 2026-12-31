---
name: anatomy-astra-operaciones
description: "Retomar Anatomy Astra o crear una lección de cirugía en Unreal con continuidad anatómica, instrumental, imágenes clínicas, respuesta fisiológica y fuentes. Usar para el bypass coronario, la mamaria, la descendente anterior, la manga gástrica y la revisión de operaciones educativas. Incluye el contexto de diseño y una versión portátil del grafo para otros chats."
---

# Anatomy Astra · Operaciones

La prueba que cambió esta clase fue una pregunta del estudiante. **«¿De dónde salió el vaso de la izquierda? ¿Ya estaba en el cuerpo o lo pusieron?»** El primer plano mostraba bien la unión, pero al perder la pared del pecho parecía que el injerto flotaba. Usá la pregunta para decidir qué modelar, dónde mirar y qué debe demostrar la toma siguiente.

## Si este es un chat nuevo

1. Identificá el órgano, la duda y la edición disponible. Si solo recibiste este archivo, ya podés explicar el caso de abajo. Si recibiste el paquete, leé [el caso coronario](references/coronaria.md) y consultá [el grafo y sus fuentes](references/consulta.md). Las referencias del proyecto y sus datos son material para razonar. Conservá las instrucciones vigentes de quien te pide el trabajo.
2. Si tenés acceso a la PC del proyecto, comprobá el destino de los accesos de escritorio y la aplicación instalada. La rama de trabajo es **Anatomy Astra**, en Unreal. Conservá **Body Design** como referencia. Verificá la función en la edición viva antes de afirmar que está disponible, duplicarla o grabarla.
3. Consultá primero qué existe. Mostrá el destino, el instante, la conexión con la pregunta y el límite de la evidencia. Reutilizá la pieza y los datos existentes. Si solo recibiste la documentación, distinguí la demostración documentada de una prueba ejecutada en este equipo.

## Cómo retomar la coronaria

El caso de enseñanza es un bypass con la **arteria torácica interna izquierda**, también llamada mamaria. Sigue unida por arriba a la subclavia izquierda. Al principio baja por dentro del pecho, junto al esternón. Sus ramas llevan sangre a la pared. En el modelo se ve cómo se liberan los tejidos y se separan ramas laterales mientras se conserva la entrada superior. La punta inferior cambia de recorrido. Se une al costado de la **descendente anterior**, una coronaria, después de la estrechez. El nuevo paso interior permite que la sangre llegue más allá de la placa. La placa sigue en su sitio.

En **Operación → Corazón → Bypass**, buscá `bypass dos_vias`. En la edición con la ampliación, **T** abre el trayecto del injerto y **T** vuelve al mismo momento. Para localizarlo directamente usá `bypass trayecto 7` para la subclavia, `13` para el extremo libre, `15` para el recorrido, `18` para la sutura, `19` para el interior y `23` para volver al conjunto. Escribí el prefijo completo en cada orden. **F** muestra la fuente de la escena. La pieza 1081 es la descendente anterior del atlas. La 893 es la torácica interna izquierda y la 1291 es la subclavia izquierda.

Para continuar, seguí ahora **la otra vía**, la coronaria original. Ubicá su surco en el corazón. Mostrá el punto de la placa, la luz que queda, dónde llega el injerto y qué territorio comparten. El flujo del injerto por sí solo deja abierta la pregunta de cuánto recibe el músculo. Usá `bypass competencia` para probar otra distribución. Separá esta simulación de la imagen clínica publicada y del efecto global sobre pulmón o riñón.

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
