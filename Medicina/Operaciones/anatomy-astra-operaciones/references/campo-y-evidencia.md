# De una pregunta visual a una relación comprobable

**Ejemplo.** «Esa línea oscura junto a la arteria, ¿es otra arteria, una sombra o una vena?» Antes de mejorar un material, buscá una referencia donde la distinción esté señalada y otra donde la cubierta siga en su sitio. Abrí [TO02](../assets/disecciones/to02.jpg) y [TO03](../assets/disecciones/to03.jpg). La primera muestra la vecindad. La segunda explica por qué el vaso puede dejar de verse.

## Volver al mismo sitio en la aplicación

Esta guía corresponde a **Campo 09**. En Operación, dentro de Bypass coronario, **J** abre Campo realista e **I** abre Disecciones. Se puede escribir `diseccion to02`, `estudio 4d` o `caso 9` en la barra de comandos. Al cambiar de versión volvé a comprobar el destino por figura, lado, pieza y texto.

| Acción | Comprobación a simple vista |
|---|---|
| En 01 Tórax abierto, girá y acercate a la pared. | El lado del paciente se reconoce al cambiar de frente a la cara interna. |
| En 02 Pared torácica, alterná Tab, **Explorar**, arrastre local, Ctrl+Z y R. | Al regresar, el trayecto está bajo la misma cubierta. La rama de control sigue en su sitio. |
| Con L cambiá la iluminación y con N ocultá las pistas. | El relieve tiene que leerse sin utilizar el brillo ni las etiquetas como única prueba. Las letras impresas de las fuentes se conservan. |
| En 03 Coronaria, usá E. En 04 Puente, volvé a usar E. | En la primera estación contrastá el recorrido con una termografía. En la segunda, girá el plano de la ecografía alrededor de la unión. |
| Con V abrí la figura 8. Con T consultá una angio-TC donde esté disponible. | Separá el caso 9, los tres ejemplos de angio-TC del banco y la anatomía del atlas. |
| Con I explorá la colección. Con F4 buscá una pregunta. | Confirmá si el resultado responde, qué aporta la imagen y a qué estructura vuelve. |
| Con G iniciá la guía. Usá Espacio para pausar y Esc para volver. | Verificá qué objeto queda activo. Durante la guía, R repite el plano y M controla la voz. |

**Cómo leer los números.** La interfaz cuenta desde uno y el grafo desde cero. `campo:0` es **01 Tórax abierto**, `campo:1` es **02 Pared torácica**, `campo:2` es **03 Coronaria** y `campo:3` es **04 Puente**. El código TC08 identifica una figura, no la estación. En ella podés comparar la superficie de 03 y estudiar la unión en 04. Cuando la ficha devuelve `vista_principal_de_campo` vacía, usá la navegación del atlas.

El gesto de apartar tejido y los cambios de luz ayudan a estudiar la ocultación. La cubierta en movimiento es una representación didáctica. No se han medido fuerzas ni resistencia de tejido. El campo manipulable abarca la pared torácica y la región del puente. Las demás zonas tienen referencias y navegación anatómica.

## Si recibiste únicamente el ZIP

Conservá la carpeta `anatomy-astra-operaciones`. Desde ella, con Python 3.9 o posterior, estas consultas solo leen los archivos del paquete. También podés abrir [el índice de imágenes](fuentes-disecciones.md) sin usar Python.

~~~powershell
python -B -X utf8 scripts/referencias.py --verificar
python -B -X utf8 scripts/referencias.py --regiones
python -B -X utf8 scripts/referencias.py --region Pulmón
python -B -X utf8 scripts/referencias.py --pieza 893
python -B -X utf8 scripts/referencias.py --ficha TO20
python -B -X utf8 scripts/referencias.py --plantilla TO01
python -B -X utf8 scripts/referencias.py --similares TO01
~~~

La plantilla copia los datos de procedencia y los indicios que ayudan a empezar. Deja en blanco la medición, las condiciones inciertas y el resultado de la prueba. Los marcadores de la figura son aproximados. Su centro se expresa en fracciones del ancho y el alto, con origen arriba a la izquierda. Describen dónde mirar en el original. La cámara orientativa del atlas y la marca de la foto usan marcos diferentes. Unirlas por el identificador de pieza no calibra el modelo.

El ZIP lleva 19 figuras originales y cuatro capturas nuevas. Hay fichas para 115 láminas de 12 regiones con direcciones de procedencia. Si una foto no viaja en el ZIP, usá su enlace y comprobá la licencia de la figura. La colección local completa está en **Vídeos → chat gpt → Medicina → Colección → Atlas de disecciones**, con las series complementarias de corazón en **Corazón → Bypass coronario → Láminas → Atlas torácico**.

## Una comparación que evita un error de lado

Probá `--similares TO01`. El lector compara los vectores de las 115 descripciones de figuras y devuelve las cinco más cercanas junto a la lista de comparaciones elegidas a mano. El cálculo usa coseno y se hace en el equipo, sin descargar pesos. En esta edición, [TO10](../assets/disecciones/to10.jpg) aparece tercera por similitud. Muestra una **arteria derecha**. Sirve para estudiar una bifurcación, pero la pregunta de partida era sobre el lado izquierdo. Comprobá la identidad 884 frente a 893. Este es un ejemplo reproducible de cómo el grafo y la lectura del original corrigen un posible salto de interpretación.

El comando compara texto ya vectorizado. Para cotejar los píxeles de una foto reproducida usá la [prueba visual](de-la-diseccion-al-modelo.md). Para que un agente nuevo interprete los puntos de lectura, usá `--plantilla` con TO01, TO02, TO20, TO21, VI09, VI10 o TC08. Esas siete figuras incluyen cuatro indicios manuales cada una. Las demás admiten la misma plantilla con el indicio que aporta el catálogo. Hay 113 fichas con centro aproximado. En TO11 y TO19 se conserva solo la pista textual y el punto de lectura queda vacío.

## Qué hace cada búsqueda

- **Lectura del documental.** [consultar.py](../scripts/consultar.py) conserva el lector de escenas, tiempo de vídeo, evidencias y orientación. Tiene 4.011 vectores de pasajes y criterios y 431 citas del proyecto. Ver [consulta y transferencia](consulta.md). Los tiempos dependen del montaje.
- **Imágenes y piezas.** [referencias.py](../scripts/referencias.py) filtra las fichas por identificador, región o pieza principal. [verificar_vinculos.py](../scripts/verificar_vinculos.py) comprueba relaciones explícitas, sin descargar modelos. La base [laminas.sqlite3](../assets/campo/laminas.sqlite3) incluye 2.248 estructuras, 1.082 nodos vasculares de referencia, 425 correspondencias, 3.664 enlaces y 381 pasajes con vectores de 384 dimensiones de `intfloat/multilingual-e5-small`. Son índices distintos, así que no sumes los conteos como si fuesen entidades únicas.
- **Búsqueda semántica de la app.** El motor local de Anatomy Astra codifica preguntas. El ZIP no contiene sus pesos. Una consulta por ID o una comprobación de vínculos se puede repetir con la biblioteca estándar. Una similitud alta sugiere qué conviene leer. Para confirmar una relación hay que revisar su fuente y su condición.

Para los datos vasculares, consultá el [trabajo del consorcio HuBMAP](https://doi.org/10.1038/s41597-023-02018-0) y la [revisión del archivo Vessel.csv](https://github.com/hubmapconsortium/hra-vccf/blob/ccc0ec1b8a8ea97fd79e88811932bf58e38936dc/Vessel.csv). Se utilizaron datos parciales de HRA-VCCF, transformados en relaciones con crédito al consorcio bajo [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Una equivalencia de nombre requiere comprobar lado, nivel de detalle y variante antes de trasladar una posición.

## Preguntas que cambian la escena

~~~powershell
python -B -X utf8 scripts/verificar_vinculos.py --relacion conexion --estado antes pieza:893 pieza:1081
python -B -X utf8 scripts/verificar_vinculos.py --relacion conexion --estado despues pieza:893 pieza:1081
python -B -X utf8 scripts/verificar_vinculos.py --relacion vecindad pieza:893 campo:vena_toracica_izq
python -B -X utf8 scripts/verificar_vinculos.py --relacion caso lamina:tc08/angiografia lamina:tc08/campo
python -B -X utf8 scripts/verificar_vinculos.py --relacion caso lamina:tc05/volumen caso:wang_2025_9
~~~

En los dos primeros comandos el par de estructuras es idéntico. Cambia el momento en que se pregunta. La unión a la descendente anterior solo está respaldada después del puente del ejemplo. En la tercera consulta se comprueba la vecindad con una vena ilustrada. Las dos últimas distinguen las vistas del caso 9 de una figura que no está acreditada como el mismo caso. «Sin respaldo» significa que falta evidencia para afirmarlo. Tampoco demuestra que sean personas distintas.

### De la foto al modelo sin confundir identidades

Estas consultas corresponden al lector del método 10.

~~~powershell
python -B -X utf8 scripts/verificar_vinculos.py --relacion comparacion lamina:tc08 pieza:1081
python -B -X utf8 scripts/verificar_vinculos.py --relacion contexto lamina:tc08 pieza:893
python -B -X utf8 scripts/verificar_vinculos.py --relacion comparacion lamina:tc08 campo:3
python -B -X utf8 scripts/verificar_vinculos.py --relacion caso lamina:tc08 campo:3
~~~

La pieza 1081 sirve de **referencia 3D** de la coronaria. La 893 está entre los **vecinos de contexto** que ofrece el modelo. Su visibilidad en una imagen concreta se comprueba en la propia figura. El mismo par TC08 y Campo 04 admite comparación por región y devuelve **estudios distintos** al preguntar por identidad. Nunca reutilices una posición en píxeles como coordenada del modelo.

### Cómo reconocer y atender una laguna

1. Guardá la pregunta exacta, el elemento, la cámara, la edición y qué se estaba intentando distinguir. Preguntá primero si el enlace ya existe. Si existe, ofrecé el destino y probá el regreso.
2. Indicá qué afirmación falta. Si la duda es «¿qué espesor tiene la grasa justo aquí?», describí qué vista aporta el borde y por qué esa vista no mide la profundidad.
3. Pedí la observación que resolvería la duda. Por ejemplo, una sección calibrada del mismo caso vinculada al reparo que se ve desde fuera. Si dos preguntas derivadas vuelven a la misma ausencia, dejá la pregunta abierta y pasá a buscar evidencia nueva.
4. Registrá cada hallazgo con origen, destino, verbo, estado previo o posterior, publicación, figura, alcance y responsable de revisión. Conservá afirmaciones contradictorias y el motivo de la discrepancia. Una simulación del equipo producirá una predicción, nunca una nueva medición de ese paciente.
5. Revisá el hallazgo con otra fuente o un control negativo. Publicá el vínculo verificado, regenerá solo los pasajes afectados y repetí la pregunta original y una que debería quedar sin respuesta. Si el problema era un rótulo o una oclusión, corregí el plano y comprobá de nuevo la lectura sin voz.

## Cómo repartir el trabajo

El grafo de investigación tiene nueve encargos. Se puede consultar cada uno con `python -B -X utf8 scripts/verificar_vinculos.py --equipo B` cambiando la última letra. Cada ficha devuelve pregunta, fuentes, insumos, resultado esperado, medición y criterio para detenerse. El orden indica qué datos hacen falta para poder probar el resultado.

| Equipo | Depende de | Qué entrega |
|---|---|---|
| A · Identidad anatómica | Inicio | Identificadores, lado, reparos y conexiones antes y después. |
| B · Evidencia visual | Inicio | Originales autorizados, pies de figura, orientación, zona visible y límites. |
| C · Lectura del principiante | Inicio | Preguntas y ejemplos independientes reservados antes de ajustar el diseño. |
| D · Visión | A y B | Máscaras de lo visible y zonas inciertas. Distingue contorno de profundidad. |
| E · Materiales en Unreal | A y B | Referencias de acabado y capturas bajo tres luces con cámara fija. |
| F · Capas móviles | A y B | Evidencia de apoyo y restauración después del gesto. |
| G · Grafo y recuperación | A y B | Relaciones trazables, condiciones y consultas que deben abstenerse. |
| I · Integración | D, E, F y G | Misma identidad en el modelo, la foto, el corte y el regreso. |
| V · Transferencia | C e I | Reconocimiento en otro caso, explicación razonada y errores de confianza. |

Una duda nueva abre una revisión vinculada a la anterior. Conservá la revisión anterior y sus observaciones. En una simulación dinámica, registrá la respuesta observada en el siguiente instante antes de modificar otra vez la entrada. Así se distinguen las dependencias entre tareas de los ciclos fisiológicos.

Para coordinar ensayos con varios equipos, usá **Anatomy Astra - Investigación coordinada del caso 9.zip** en la carpeta del Atlas de disecciones. Incluye el lector de encargos y la comprobación de informes. Antes de cambiar el grafo, contrastá las identidades de caso, la presencia de la fuente y los límites de las conclusiones.

## Qué se midió hasta ahora

El ensayo de búsqueda con 24 preguntas de control encontró una lámina pertinente en primer lugar en 23 ocasiones y entre las dos primeras en las 24. En las 12 preguntas usadas para ajustar el orden, el primer puesto pasó de 9 a 12 aciertos. En otras 12 reservadas para contraste, se mantuvo en 9 y las tres restantes quedaron segundas. Los nueve controles ajenos al tema se descartaron. Esta prueba interna mide recuperación de referencias. Falta medir si estudiantes nuevos reconocen las relaciones en casos distintos.

[Volver a los casos](casos-aislados.md) · [Ver la técnica de reconstrucción](de-la-diseccion-al-modelo.md)
