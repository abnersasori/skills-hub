# De una disección aislada al modelo en Unreal

**Empezá por una foto en la que se pueda seguir la pieza.** Aislada significa que alguien expuso la estructura. Conviene que en la foto aún se vea el lugar donde se apoya, una conexión y algún vecino que indique la orientación. Un vaso recortado sobre negro informa sobre su silueta. Para volver a situarlo hace falta el contexto que se perdió al recortarlo.

Hay fotografías reales de disección y cirugía en los ejemplos. Abrí solo las necesarias y conservá autor, figura, procedencia y licencia. El objetivo es explicar anatomía y reconstrucción. Esta práctica no acredita precisión para operar.

## La primera comparación

Abrí [la pared torácica preparada](../assets/disecciones/to01.png) y [la comparación en Anatomy Astra](../assets/vistas/02.jpg). En la captura, tapá primero el panel de la derecha. Ubicá el esternón y describí por dónde desciende cada arteria. Destapá el original y buscá una diferencia que siga presente al cambiar la luz. Acabás de separar una pregunta de forma de una pregunta de acabado.

[Spindler y colaboradores, figura 1](https://journals.publisso.de/en/publisso_gold/export/pdf/article/934/iprs000111.pdf#page=4) muestra una pared preparada. La cara que mira al interior del tórax queda hacia la cámara. En la orientación adoptada para este encuadre, con la cabeza arriba, la izquierda del cuerpo coincide con la izquierda de la pantalla. La foto publicada carece de una marca explícita de lado. Si existe la posibilidad de una inversión, dejá la lateralidad del donante sin confirmar. En una vista frontal exterior con la cabeza arriba, la izquierda del cuerpo se ve a la derecha. El autor describe preparación y fijación de las muestras. El color de esta pieza sirve como referencia de esa preparación. Para representar tejido vivo buscá además un campo operatorio.

![La pared aislada y la reconstrucción comparadas en Unreal](../assets/vistas/02.jpg)

**Primera pregunta de control.** Si se ocultan los rótulos, ¿qué impide confundir la arteria izquierda con la derecha? Hay que poder responder con la cara observada, el eje del esternón, la posición del cuello y el recorrido del vaso. El lugar de la etiqueta en la pantalla puede cambiar.

## 1 · Encontrar imágenes que de verdad ayuden a modelar

1. Formulá una duda que se pueda resolver mirando. Por ejemplo, «¿qué cubre el vaso cuando la pared está intacta?» o «¿esa mancha es una rama, una vena o una sombra?». Elegí la estructura, especificá el lado, el tejido de apoyo y la cara que esperás ver.
2. Revisá el atlas local por región y por pieza antes de buscar otra copia. Elegí una foto abierta, otra más cerrada y una que contradiga la primera hipótesis. Para investigar la arteria de este ejemplo podés empezar con `python -B -X utf8 scripts/referencias.py --pieza 893`.
3. Para buscar en Internet combiná el nombre anatómico, el vecino que debe seguir en la foto, la cara y el modo de adquisición. Usá la búsqueda de imágenes para descubrir candidatos. Llegá al artículo y a la figura completa. Leé la leyenda, el método, las abreviaturas, la orientación y el aviso de derechos de esa figura. Si falta el original, conservá el enlace como pista.
4. Buscá explícitamente lo que falta en la primera foto. Si retiraron la fascia, necesitás otra vista con fascia. Si ocultaron el origen, buscá la continuidad proximal. Si falta profundidad, buscá una sección o un volumen de ese caso. Si falta movilidad, buscá fases o una secuencia del mismo campo. Si estás comparando personas distintas, describí la relación común y lo que varía.
5. Separá la preparación de la anatomía. Anotá fijación, inyección de contraste o colorante, tracción, cortes, retracción y objetos en el campo únicamente cuando estén documentados. El fondo de la mesa, las flechas, el instrumental y los bordes del recorte quedan fuera de la textura anatómica.
6. Guardá una sola copia permitida de cada original con su huella. Una ampliación conserva el identificador de la imagen y lleva su rectángulo de origen. Revisá posibles exclusiones de material de terceros. Si no hay permiso de redistribución, usá el enlace y tu propia descripción. Respetá la privacidad y el contexto de donación.

| Si querés resolver | Consulta inicial sugerida en inglés | Qué debe quedar dentro del cuadro |
|---|---|---|
| De qué lado baja la torácica | `internal thoracic artery branches sternum cadaver anterior chest wall internal surface dissection` | Esternón, ambos lados, costillas y ramas |
| Qué vaso la acompaña | `internal thoracic vein artery intercostal space cadaver bifurcation medial lateral` | Ambos vasos, espacios marcados y orientación |
| Qué se retiró para verla | `internal mammary artery transversus thoracis endothoracic fascia operative photograph` | Borde del tejido, zona cubierta y zona expuesta |
| Por qué desaparece una coronaria | `epicardial fat LAD intraoperative photograph coronary angiogram 4D CCTA` | Rama, grasa y referencia de posición entre modalidades |
| Dónde entran los vasos del pulmón | `isolated left lung medial surface pulmonary hilum cadaver bronchi artery vein variations` | Bronquio, arteria, venas y rosa de orientación |
| Qué mantiene el uréter en su lugar | `renal fascia perirenal fat ureter cadaver dissection retroperitoneoscopic histology` | Riñón, hilio, cubierta, uréter y plano de corte |

Cambiá las palabras de búsqueda según el nombre usado en el artículo. Que el buscador sugiera una imagen no demuestra que corresponda a la pieza, lado o persona estudiados.

## 2 · Leer la imagen antes de dibujar

Hacé tres pasadas. En la primera describí solo lo visible. En la segunda reconstruí qué se retiró y qué lo sostiene. En la tercera anotá qué observación podría hacerte cambiar de opinión.

- **Ejes y observador.** Registrá superior, inferior, medial, lateral, cara de la pieza y dirección de la cámara. Un dibujo volteado para que se parezca destruye la lateralidad. Si faltan indicadores dejá el lado sin confirmar.
- **Geometría.** Marcá una referencia rígida, el eje de la estructura, los puntos donde cambia de dirección, las ramas, los bordes libres y la última zona visible. Dejá por lo menos una referencia fuera del ajuste para comprobar el resultado. Anotá los intervalos ocultos por separado.
- **Profundidad.** La silueta en una foto fija limita una proyección. Dos tubos que se cruzan en pantalla pueden estar separados. Confirmá la superposición con un segundo ángulo del mismo campo, un corte o un volumen. Usá milímetros solo si la escala y el plano de medición son válidos.
- **Apariencia.** Diferenciá luz, relieve y tejido. Una reflexión muy blanca puede ocultar detalle. Una zona oscura puede ser una sombra de contacto. Delimitá máscaras distintas para grasa, fascia, vasos, músculo, hueso, reflejos, vacío e instrumental. Registrá las dudas en el borde, sin rellenarlas como si fueran observaciones.
- **Identidad.** Asociá cada afirmación a una pieza, una condición y una fuente. En una misma toma puede haber una superficie del atlas, una vena ilustrativa y una fotografía de otro donante. Indicá cuál es cuál.

## 3 · Recrear el encuadre sin deformar la anatomía

1. Encontrá en el cuerpo la pieza con su identificador. Mostrá primero dónde queda, qué tiene al lado y qué la sostiene. Guardá el identificador, la transformación, la cámara y la fase. Aislá ocultando alrededor. Conservá una o dos referencias y los extremos que entran o salen. Al recuperar el cuerpo, el objeto debe seguir en las mismas coordenadas.
2. Ajustá la cámara con los reparos, antes de tocar la malla. Alineá los ejes y el centro, ajustá distancia y campo visual. Si la foto es de otra persona compará dirección, proporción y orden de las estructuras. No fuerces una coincidencia exacta en todos los puntos. Guardá esa cámara para repetir la vista.
3. Empezá con material mate de color uniforme. Modelá el volumen que sostiene la pieza y las depresiones donde se apoya. Trazá el eje en 3D sobre esa superficie. Variá el calibre, la sección y las uniones donde lo permita la referencia. Una ramificación debe salir de una unión con continuidad, también al verla de perfil. Marcá aparte los tramos estimados.
4. Volvé a colocar las cubiertas de profundo a superficial. Una banda que desaparece detrás de otra necesita continuidad espacial. Sujetá la capa a triángulos o puntos de la malla de soporte. En una superficie móvil, reconstruí la posición a partir de sus anclas y la fase, manteniendo el desplazamiento local. Al apartar tejido, controlá contacto, tensión visual, colisión y retorno. Sin ensayo de carga, el movimiento es ilustrativo.
5. Alterná **Atlas** y **Campo** conservando cámara, fase, pieza seleccionada y origen. En Atlas se ve la estructura y su red inmediata. Campo incluye obstáculos visuales y permite explorar. En el acercamiento mantené un borde o bifurcación que ya se haya nombrado. Al volver, verificá que siga sobre la misma región.
6. Mirá la vista inicial, una oblicua y un perfil. Si el vaso flota al girar, corregí el anclaje. Si cambia de lado, revisá la transformación. Si una rama se corta bajo la grasa, inspeccioná la continuidad en Atlas. Recién después ajustá el material.

## 4 · Pasar del relieve al material

Tomá la disección como referencia de **forma**. Para el **acabado** compará escenas con técnica y estado del tejido conocidos. En [TO03](../assets/disecciones/to03.jpg) y [TO04](../assets/disecciones/to04.jpg) hay luz de campo y tracción. Separá visualmente las herramientas. En [TO02](../assets/disecciones/to02.jpg) el color aparente ayuda a seguir dos trayectos, pero también hay una bifurcación y marcas de orientación. Apoyate en ellas.

- A escala grande, construí masas y surcos. En la grasa, alterná lóbulos de tamaños distintos y tabiques. En la fascia, observá el tejido que se transparenta. En los vasos, cuidá el contacto y los cambios de diámetro.
- A escala intermedia, fijá la dirección de fibras y vasos finos a coordenadas de superficie en reposo. Al mover la cámara el brillo puede viajar. La fibra tiene que permanecer unida a la pieza.
- A escala fina, separá color base, rugosidad, normales y dispersión subsuperficial. Evitá hornear luces, sangre superficial, marcas o sombras en el color base del órgano. Compará luz neutra y oblicua con encuadre y exposición registrados.
- Para comparar regiones, excluí texto, fondo, instrumentos, reflejos saturados y áreas sin correspondencia. Registrá histograma, dispersión y contraste local. Una foto sin calibración no permite derivar la reflectancia física del tejido. Usá [el ensayo de material y apoyo](vista-material-y-apoyo.md) para distinguir parecido visual de medición.

## 5 · Probar una coincidencia y reconocer su límite

Con OpenCV y NumPy ya disponibles, `python -B -X utf8 scripts/cotejar_imagen.py` compara la [fotografía original](../assets/disecciones/to01.png) con las dos áreas de la [captura](../assets/vistas/02.jpg). La prueba usa características locales SIFT, coincidencias mutuas y una transformación de escala uniforme, rotación y traslación estimada con RANSAC. Reserva uno de cada cuatro pares para la comprobación. No modifica las imágenes.

En la prueba inicial de esta edición se obtuvieron **398 pares** en la fotografía reproducida, con 100 reservados y una mediana de error de **0,247 píxeles** en esos 100. En el render de la izquierda quedaron **cero pares** tras los filtros. Los valores pueden variar con la versión de OpenCV. La conclusión útil es que se reconoció la reproducción de la foto. Esa prueba no informa del error anatómico del modelo.

Para comprobar el render usá una segunda vista, el recorrido de los ejes, el contacto con la pared, la continuidad de las conexiones y los reparos que reservaste. Si el modelo y la foto representan individuos distintos, informá acuerdos y diferencias por relación. No les asignes un error de registro en milímetros.

## 6 · Criterio de entrega

Mostrá original completo con crédito, ampliación con su posición, recreación en el mismo ángulo, vista oblicua, cubierta repuesta y regreso al cuerpo. En la app mantené todo dentro de Unreal. En el documental omití tiempos muertos y cambios de menú. La prueba sin voz es que se entienda de dónde salió la pieza, por dónde pasa y qué la tapa. Pedí después a una persona nueva que la reconozca en otro ejemplar y que diga qué parte no puede ver.

Si la duda persiste, guardá el punto exacto donde se perdió la referencia, la afirmación en disputa y la imagen que haría falta. Para ver ejemplos de pulmón, riñón y coronaria, abrí [los casos comparados](casos-aislados.md). Para devolver preguntas a los equipos, consultá [la guía de evidencia](campo-y-evidencia.md).
