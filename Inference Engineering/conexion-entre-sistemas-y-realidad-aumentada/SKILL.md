---
name: conexion-entre-sistemas-y-realidad-aumentada
description: "Convertir relaciones recuperadas por Graph RAG en una visualización espacial y verificable. Usar al mostrar en un modelo 3D cómo se conectan dos sistemas, qué transporta una interfaz, dónde se mide un cambio o cómo volver al origen. Sirve para ingeniería, procesos, software y anatomía, con ejemplos en Unreal."
---

# Conexión entre sistemas y realidad aumentada

Antes de acercar la cámara, identificá qué entrega una parte, qué recibe la otra y en qué punto se podría verificar el intercambio. El usuario debe poder señalar ambos extremos, seguir el trayecto y volver a la pregunta que lo inició.

**Dos preguntas para dirigir la vista.** ¿De dónde viene lo que aparece aquí? ¿Qué tendría que ver si algo cambiara en el origen? Para contestarlas, usá la identidad de la pieza o del evento y su estado en ese instante. Representá aparte los enlaces físicos, los datos y las decisiones de control.

- En una máquina, seguí la orden desde el controlador hasta la bomba. Después seguí el fluido por la tubería hasta el caudalímetro. Una señal de encendido puede estar presente con la lectura de caudal pendiente.
- En software, seguí el mismo identificador desde la reserva al evento y del evento al mensaje. Si falta confirmación de entrega, detené la línea de estado en el último registro comprobado.
- En el cuerpo, seguí la misma arteria desde la pared del pecho, conservá el origen visible y mostrá cómo se conecta su otro extremo. Después ubicá la sonda que mide el paso de sangre.

Usá [estos tres ejemplos del contrato](references/vistas.json) para situar una observación. Cuando recibas solo esta guía, bastan el modelo, la documentación y la pregunta para proponer el recorrido. Si falta una medida, indicá qué haría falta comprobar en lugar de representar la hipótesis como resultado.

<!-- contexto-verificado:inicio -->

## Cómo comparar la orden y el caudal sin borrar la demora

Buscá una marca independiente que ambos equipos hayan registrado, por ejemplo un pulso de sincronización con el mismo identificador.

En el circuito B, `RUN_CMD` registra la orden. FT-7 mide el retorno. Alinear el encendido con el primer cambio de caudal eliminaría justamente la demora que querés observar. Guardá por equipo la hora original, la unidad, la resolución y la fuente del reloj.

Como ensayo, usá dos pulsos que encierren el tramo para estimar desfase y deriva. Contrastá la conversión con una tercera marca. Superponé las trazas solo si el error de alineación, incluido el muestreo, permite distinguir el intervalo que estudiás. Si falta esa evidencia, conservá dos ejes y dejá la demora sin determinar.

### Prueba para repetir

Introducí una demora simulada de 300 ms con una incertidumbre total de 20 ms. Debe seguir visible después del ajuste. Retirá las marcas y comprobá que desaparezca la comparación temporal.

> El ejemplo de FT-7 carece de un registro de sincronización entre equipos.

_Referencias del caso_  [visualizacion.md](<references/visualizacion.md>) · `casos.json` · `LEEME.md`

<!-- contexto-verificado:fin -->

## Ver en 3D lo que encontró Graph RAG

Antes de mostrar la solución, reservá una pausa para que el alumno pueda señalar o predecir algo. Con **Vista del principiante**, recibí el lugar de la duda, corregí la primera conexión que se pierde y probá de nuevo desde ese punto. Conservá por separado la clave del autor. Sin esa skill, pedile al alumno que siga la pieza desde otra posición y justifique con qué observación cambiaría su conclusión.

Esta skill presenta en el modelo la relación que investiga **Graph RAG · Inferencia recursiva**, ubicada en Skills → Inference Engineering → Graph RAG. Abrí [Cómo mostrar una conexión entre sistemas](references/visualizacion.md). Si recibís un contrato `vista-de-sistema/1`, comprobá la entidad y el instante, mostrá los puertos conectados y distinguí la señal simulada de una medición. Si la evidencia falta, señalá dónde se obtendría. Devolvé la duda con su ancla. No des por resuelta la conexión solo porque ambas piezas aparezcan en pantalla.

Fuera de la medicina aplicá el mismo principio al equipo, al proceso industrial o al dato informático. Elegí los nombres del proyecto y su visor. Los accesos y rutas de Anatomy Astra de los ejemplos corresponden a esa solución.

## Aplicación al atlas de Anatomy Astra

1. Abrí el proyecto de trabajo y comprobá qué edición arranca el acceso directo. Conservá el original y guardá una revisión recuperable. En Anatomy Astra usá el proyecto propio de Unreal y respetá Body Design.
2. Consultá por intención en el índice vectorial y recorré los vínculos tipados. Abrí los mejores destinos, revisá qué permiten hacer y ampliá lo existente. Ante un posible duplicado, mostrá la coincidencia y el comando para abrirla. La decisión de fusionar corresponde al autor.
3. Elegí una sola pregunta comprobable por tramo. Dibujá la cadena de dependencia desde la pieza y sus conexiones hasta la función, la señal, la evidencia y la consecuencia. Distribuí geometría, ciencia, código, imagen y voz en paralelo cuando se haya autorizado. Cada área entrega el mismo identificador, orientación, escala, reloj y versión.
4. Registrá qué sale del modelo anatómico, qué se midió y qué se supuso. Cerrá primero un recorrido completo. Las ramas nuevas deben volver al punto de partida.

## Mantené el lugar

Cuando el detalle se produce durante la acción, seguí [Del gesto al detalle](references/del-acto-al-detalle.md). Mostrá qué componente entra en contacto, qué cambia localmente y qué permanece intacto. Vinculá las cámaras por un mismo reloj. Conservá el entorno suficiente para volver a identificar el lugar. Si el equipo retira algo, seguí el recorrido hasta el depósito o la salida y distinguí lo medido de lo inferido.

- Abrí una sola ventana nativa. En Anatomy Astra ofrecé **Fisiología** y **Operación** antes de entrar. La primera conserva anatomía, funcionamiento, biofísica, historia, medición, diagnóstico, patologías y farmacología. La segunda parte del mismo personaje y resalta el territorio afectado.
- Mostrá por un momento el conjunto, lateralidad, vecinos y soportes. Al aislar, conservá la pieza original y sus entradas y salidas. Permití recuperar el contexto. Un vaso debe poder seguirse hasta el lugar del que viene y hacia donde va.
- Acercate por anclas. Señalá dónde se hará el corte, abrí el mismo volumen y conservá una referencia visible al pasar de órgano a tejido, célula, proteína y fenómeno. Si cambia la procedencia de la geometría, anunciá el cambio de escala y la correspondencia aproximada. No inventes continuidad celular individual.
- En una superficie de tejido, contrastá forma y material con referencias. Ajustá la dirección de fibra, el relieve, la dispersión de luz, la rugosidad y la película superficial. Verificá la silueta, las inserciones y el corte con luz rasante y luz suave. Evitá texturas que pinten una cavidad sobre un volumen cerrado.
- Usá la mitad izquierda para el modelo y la derecha para lo observado. Señalá el mismo rasgo en ambas. Indicá orientación, plano, unidades, técnica, procedencia y alcance. Si dos vistas vienen de personas distintas, dejalo visible también al ampliar. Explicá cómo se adquirió la señal, por qué se ve así y qué queda sin demostrar.
- En el último nivel ofrecé las bases físicas y químicas y sus fuentes. Conservá cámara, instante, parte y estado previo al volver. La realidad aumentada de escritorio no acredita registro sobre una persona física.

## Hacé visible la causalidad

Aplicá la [ficha de cada paso](references/paso-procedural.md) a todo procedimiento, desde el primer movimiento hasta la comprobación final. Presentá primero el recorrido estándar de la variante seleccionada. El usuario puede completarlo de corrido. Hacé que cada desvío se abra desde la etapa afectada y permita regresar a ella.

En cada intervención, seguí la [respuesta fisiológica de otros órganos](references/accion-y-respuesta.md). Comprobá cómo cambian la anatomía, la señal y el momento de observación. En el ejemplo de estómago y pulmón, separá los minutos de la ventilación y el tiempo de recuperación digestiva.

Usá [contratos y reloj](references/contratos-y-reloj.md) al tocar datos, relaciones, parámetros, mediciones o comparaciones. Usá [dirección de la escena](references/direccion-de-la-escena.md) para preparar una vista, un caso clínico, una operación o un capítulo. Verificá con [pruebas del recorrido](references/pruebas-del-recorrido.md) antes de entregar.

- Conservá una referencia estable. Mostrá una desviación, pedí una predicción y revelá el dato que permite discriminar las causas. Rebobiná al instante guardado y variá una entrada a la vez. Compará las trazas con los mismos ejes. Permití volver a la historia documentada.
- Calculá el grafo del instante en orden de dependencia. Los efectos de retorno entran por el estado del instante siguiente. Explicá si el regulador es un profesional, el propio organismo o un dispositivo. Separá medición, interpretación y acción. Para un equipo automático identificá el controlador y sus límites antes de llamarlo lazo cerrado.
- Conservá el medio publicado como evidencia inmutable. Nunca redibujes una señal real para que encaje con la simulación. Separá un desenlace publicado de una respuesta hipotética. Un fármaco, un cambio transitorio y un desenlace clínico requieren evidencia distinta.
- Al contrastar el modelo con mediciones, conservá la fase y el encuadre. Identificá el denominador, el dato usado para el ajuste y otra magnitud que pueda revelar un fallo. Mostrá el desacuerdo cuando lo haya.
- Al enseñar una imagen instrumental, situá la sonda o la fuente en el modelo y seguí el plano hasta la imagen. Si los ritmos son distintos, mostrá las dos bases de tiempo y explicá el rasgo que permite comparar los instantes. Separá las marcas revisadas de las zonas orientativas.
- Al recrear una operación, colocá a la persona junto a la mesa. Mostrá el equipo completo en 3D, su conexión, la maniobra, el contacto, el efecto interno y, después, el acercamiento a su propia pantalla activa. Seguí [la guía del quirófano](references/accion-y-respuesta.md#dentro-del-quirófano) y revisá la escena sin voz.
- Publicá en Videos/chat gpt/Medicina, dentro de carpetas por órgano y procedimiento. Comprobá [la organización de la biblioteca](references/accion-y-respuesta.md#entrega-organizada-por-órgano-y-procedimiento), las referencias y las versiones.
- Cuando algo se libera o cambia de lugar, [seguí la misma pieza desde su origen hasta su destino](references/accion-y-respuesta.md#continuidad-de-origen-a-destino).
- Controlá [los temporales, el disco y la memoria de trabajo](references/accion-y-respuesta.md#disco-y-memoria-de-trabajo) durante la producción.
- Para documentales, capturá las vistas nativas con voz clara, subtítulos legibles y tiempo suficiente para leer el hallazgo. Cortá esperas y cambios de interfaz. Conservá los movimientos que explican anatomía, orientación, tiempo y causalidad. En esta solución no uses Flow ni gastes créditos.

## Varias cámaras y tomas sincronizadas en tiempo real

No te limites a una sola vista cuando el entorno 3D o Cinema Studio te permite montar **tantas cámaras simultáneas como necesités en el mismo reloj `t`** (2, 3, decenas o hasta 100):

- **Seguimiento simultáneo multi-toma:** podés asignar una cámara fija al conjunto, otra siguiendo un eje o movimiento concreto, otra siguiendo un elemento paralelo y otra con **Rayos X / transparencia selectiva** según lo que exija la conexión.
- **Control en tiempo real:** permití cambiar entre cámaras en vivo, ajustar sus encuadres y ángulos sobre la marcha y modificar la visibilidad de cada cámara o capa sin perder el instante ni reiniciar la escena.


