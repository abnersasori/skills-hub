# Del esternón a la coronaria en 22 planos

Todos los minutos son de inicio visual a 24 cuadros por segundo, redondeados al milisegundo. En el reproductor situate un segundo después si el control solo acepta segundos enteros. F4 recibe el comando, incluidos los espacios. El número visible empieza en 1. El índice interno empieza en 0.

En la clase corta las vistas son consecutivas. En la película completa aparecen en cuatro bloques. Entre 18 y 19 se ve el pericardio. Entre 20 y 21 aparecen otros preparativos. Entre 21 y 22 se amplía la unión. Buscá el inicio de cada bloque por separado.

| En F4 | Las arterias de la pared torácica · 05:01 | Del tórax al corazón · 45:10 | Qué se ve |
|---|---:|---:|---|
| `bypass pared 1` | 00:00.000 | 13:08.625 | [El hueso bajo la piel](#vista-1) |
| `bypass pared 2` | 00:12.792 | 13:21.417 | [La cara profunda del pecho](#vista-2) |
| `bypass pared 3` | 00:25.375 | 13:34.000 | [Una guía en el centro](#vista-3) |
| `bypass pared 4` | 00:37.667 | 13:46.292 | [Una arteria a cada lado](#vista-4) |
| `bypass pared 5` | 00:51.750 | 14:00.375 | [Las ramas del esternón](#vista-5) |
| `bypass pared 6` | 01:06.500 | 14:15.125 | [La arteria tiene un lecho](#vista-6) |
| `bypass pared 7` | 01:21.125 | 14:29.750 | [Una conexión entre ramas](#vista-7) |
| `bypass pared 8` | 01:35.542 | 14:44.167 | [De los cortes al volumen](#vista-8) |
| `bypass pared 9` | 01:50.292 | 14:58.917 | [La división del esternón](#vista-9) |
| `bypass pared 10` | 02:05.750 | 15:14.375 | [La pared se mueve en conjunto](#vista-10) |
| `bypass pared 11` | 02:19.500 | 15:28.125 | [El hueso también sangra](#vista-11) |
| `bypass pared 12` | 02:33.917 | 15:42.542 | [Controlar y volver a mirar](#vista-12) |
| `bypass pared 13` | 02:47.792 | 15:56.417 | [El límite de la apertura](#vista-13) |
| `bypass pared 14` | 03:01.417 | 16:10.042 | [El origen de la mamaria izquierda](#vista-14) |
| `bypass pared 15` | 03:13.792 | 16:22.417 | [La pared ya tenía ese vaso](#vista-15) |
| `bypass pared 16` | 03:28.125 | 16:36.750 | [Una rama y el tronco](#vista-16) |
| `bypass pared 17` | 03:43.042 | 16:51.667 | [Un extremo que puede moverse](#vista-17) |
| `bypass pared 18` | 03:55.250 | 17:03.875 | [La entrada sigue conectada](#vista-18) |
| `bypass pared 19` | 04:08.458 | 17:58.583 | [De la pared al corazón](#vista-19) |
| `bypass pared 20` | 04:21.833 | 18:11.958 | [Más allá del estrechamiento](#vista-20) |
| `bypass pared 21` | 04:35.333 | 20:29.375 | [La unión de los dos vasos](#vista-21) |
| `bypass pared 22` | 04:46.875 | 21:39.333 | [Una nueva vía de entrada](#vista-22) |

En la edición anterior **Un puente para el corazón · Edición integrada**, 10:41 inicia la explicación del conducto. En la completa de 45:10, 10:41 corresponde a `bypass borde 12`. La clase corta dura 05:00.750 y la completa 45:10.333. Los rótulos de duración usan segundos redondeados.

Para comparar una frase en los dos montajes y ver el comando correspondiente, ejecutá desde la carpeta de la skill

~~~powershell
python -B scripts/recorrido.py --edicion completa --tiempo 21:44
python -B scripts/recorrido.py --vista 14 --json
python -B scripts/consultar.py --edicion completa --tiempo 16:12
~~~

Cada ficha distingue la indicación de puesta en escena, la voz de la clase ya grabada y la prueba del plano. Las figuras 1, 2, 5 y 6 en la pantalla pertenecen a [Spindler y colaboradores](https://doi.org/10.3205/iprs000111). La fuente al pie de cada ficha sustenta su explicación y puede corresponder a otra publicación. Para interpretar las imágenes leé [la comparación visual](atlas-visual.md).

## Vista 1

**El hueso bajo la piel** · ¿Dónde empieza el acceso?

`bypass pared 1` · Clase 00:00.000 a 00:12.792 · Película 13:08.625 a 13:21.417

**Acceso anterior y vista interna.** Mostrá primero el esternón. Emparejá los puntos de referencia en los dos lados del mismo hueso.

**Voz de la clase.** «Vamos a mirar el pecho desde dos lados. A la izquierda de tu pantalla ya se apartaron la piel y la grasa. En el centro queda a la vista un hueso. Es el esternón.»

**Prueba sin voz.** Tapa un instante el modelo de la derecha. ¿Se distingue ahora qué quedaba detrás del hueso?

**Qué permite afirmar.** La vista del interior es una cámara virtual. Se retiran órganos del campo para aprender a orientarse.

Referencia tridimensional en el mismo reloj. [Cleveland Clinic · Esternotomía. Apertura del esternón y riesgos](https://my.clevelandclinic.org/health/treatments/24016-sternotomy)

Ruta de regreso en el curso · `bypass esternon`, frase 1. En el código · `AstraAccesoTorax::Construir, etapa 6`.

## Vista 2

**La cara profunda del pecho** · ¿Qué se ve en la fotografía?

`bypass pared 2` · Clase 00:12.792 a 00:25.375 · Película 13:21.417 a 13:34.000

**Cavidad hacia pared anterior.** Fijá el extremo superior del esternón. Buscá los dos trayectos y solo después pasá a la foto contigua.

**Voz de la clase.** «Ahora estamos dentro del tórax, mirando hacia adelante. En esta vista, la izquierda de la persona queda a tu izquierda. Al lado tenés una fotografía de una disección humana.»

**Prueba sin voz.** El observador está del lado del corazón. La izquierda del paciente aparece a la izquierda.

**Qué permite afirmar.** El modelo usa sus propias referencias de izquierda y derecha. La lámina carece de marcas de lateralidad.

Figura 1 de Spindler en la vista vecina. [Spindler y cols. · Vasos de la pared anterior · 2017 · Fig. 1 · CC BY 4.0](https://journals.publisso.de/en/publisso_gold/export/pdf/article/934/iprs000111.pdf#page=4)

Ruta de regreso en el curso · `bypass mamaria`, frase 1. En el código · `AtlasPared::Interna, índice 1`.

## Vista 3

**Una guía en el centro** · ¿Cómo reconozco el esternón?

`bypass pared 3` · Clase 00:25.375 a 00:37.667 · Película 13:34.000 a 13:46.292

**Mismo eje, cámara más cerca.** Seguí un cartílago hacia la línea media. Mantené la arteria elegida y un tramo de su vecina contralateral.

**Voz de la clase.** «En la foto, buscá la franja clara que baja por el centro. Esa es la zona del esternón. A cada lado se acercan los cartílagos que unen varias costillas con el hueso.»

**Prueba sin voz.** Una línea vertical por sí sola podría ser otro tejido. Hacé reconocibles las entradas transversales.

**Qué permite afirmar.** El material anatómico de esta fotografía se conservó en alcohol. El color de la pieza no equivale al de un campo quirúrgico vivo.

Figura 1 de Spindler en la vista vecina. [Spindler y cols. · Vasos de la pared anterior · 2017 · Fig. 1 · CC BY 4.0](https://journals.publisso.de/en/publisso_gold/export/pdf/article/934/iprs000111.pdf#page=4)

Ruta de regreso en el curso · `bypass mamaria`, frase 2. En el código · `AtlasPared::Interna, índice 2`.

## Vista 4

**Una arteria a cada lado** · ¿Es una vena o una arteria?

`bypass pared 4` · Clase 00:37.667 a 00:51.750 · Película 13:46.292 a 14:00.375

**Pared profunda y vaso compañero.** Conservá la arteria 893 y el dibujo de su vena satélite. Mostrá la continuación de cada una.

**Voz de la clase.** «Las dos líneas rosadas que señalamos son arterias torácicas internas. También se llaman mamarias internas. Para este puente vamos a seguir la izquierda. La derecha queda en la pared.»

**Prueba sin voz.** La identificación depende del árbol al que pertenecen. Una vena recreada no recibe el ID de la 893.

**Qué permite afirmar.** Identificación según la leyenda de la figura. El trayecto varía entre personas. Los vasos acompañantes del modelo son ilustrativos.

Figura 1 de Spindler en la vista vecina. [Spindler y cols. · Vasos de la pared anterior · 2017 · Fig. 1 · CC BY 4.0](https://journals.publisso.de/en/publisso_gold/export/pdf/article/934/iprs000111.pdf#page=4)

Ruta de regreso en el curso · `bypass mamaria`, frase 3. En el código · `AtlasPared::Interna, índice 3`.

## Vista 5

**Las ramas del esternón** · ¿A dónde va la sangre antes del puente?

`bypass pared 5` · Clase 00:51.750 a 01:06.500 · Película 14:00.375 a 14:15.125

**Del tronco a la caja torácica.** Desplazá el foco desde el vaso longitudinal a una rama que llega al esternón. Volvé unos milímetros y seguí otra hacia el espacio intercostal.

**Voz de la clase.** «Acerquémonos a una de esas arterias. Una rama fina se dirige hacia el esternón. Otra se aleja hacia los espacios entre las costillas. Así recibe sangre parte de la propia pared del pecho.»

**Prueba sin voz.** Se reconocen territorio de salida y tejido de apoyo. El número de ramas corresponde al ejemplo.

**Qué permite afirmar.** Las ramas del modelo representan una distribución posible. No son una copia punto por punto de las de esta persona.

Figura 2 de Spindler en la vista vecina. [Spindler y cols. · Troncos y ramas de las arterias torácicas internas · Fig. 2 · CC BY 4.0](https://journals.publisso.de/en/publisso_gold/export/pdf/article/934/iprs000111.pdf#page=4)

Ruta de regreso en el curso · `bypass mamaria`, frase 4. En el código · `AtlasPared::Interna, índice 4`.

## Vista 6

**La arteria tiene un lecho** · ¿Qué sostiene el vaso?

`bypass pared 6` · Clase 01:06.500 a 01:21.125 · Película 14:15.125 a 14:29.750

**Plano oblicuo sobre el lecho.** Dejá fascia y tejido vecino por debajo del vaso. Mantené cerca la ramificación de la siguiente vista.

**Voz de la clase.** «Mirá el tejido claro que rodea la arteria. Ahí hay grasa y láminas finas de tejido conectivo. Una de esas láminas es la fascia. La arteria descansa en ese lecho, junto a venas pequeñas.»

**Prueba sin voz.** En un leve cambio de cámara la sombra sigue el contacto. El vaso no queda dibujado sobre el fondo.

**Qué permite afirmar.** El relieve de tejido y los pliegues de fascia combinan datos del atlas y reconstrucción didáctica. La imagen procede de una disección.

Figura 2 de Spindler en la vista vecina. [Spindler y cols. · Troncos y ramas de las arterias torácicas internas · Fig. 2 · CC BY 4.0](https://journals.publisso.de/en/publisso_gold/export/pdf/article/934/iprs000111.pdf#page=4)

Ruta de regreso en el curso · `bypass mamaria`, frase 4. En el código · `AtlasPared::Interna, índice 5`.

## Vista 7

**Una conexión entre ramas** · ¿Qué demuestra una disección?

`bypass pared 7` · Clase 01:21.125 a 01:35.542 · Película 14:29.750 a 14:44.167

**Detalle de la unión común.** En la figura 5 seguí el pequeño tronco hasta su bifurcación. Encontrá el mismo tipo de conexión en la geometría. Apagá las marcas propias con P.

**Voz de la clase.** «En esta ampliación seguí la flecha negra. Señala una conexión entre ramas. Podemos ver que hay un camino por el que podría circular la sangre. La foto sola no nos dice cuánto circula.»

**Prueba sin voz.** Una forma similar ayuda a explicar la conexión. Esta foto no indica caudal.

**Qué permite afirmar.** La fotografía muestra una disposición de vasos en una pieza anatómica. El modelo contiguo ilustra el tipo de ramificación.

Figura 5 de Spindler en la vista vecina. [Spindler y cols. · Conexiones entre ramas · Fig. 5 · CC BY 4.0](https://journals.publisso.de/en/publisso_gold/export/pdf/article/934/iprs000111.pdf#page=5)

Ruta de regreso en el curso · `bypass mamaria`, frase 4. En el código · `AtlasPared::Interna, índice 6`.

## Vista 8

**De los cortes al volumen** · ¿Por qué hay vasos de color rosa?

`bypass pared 8` · Clase 01:35.542 a 01:50.292 · Película 14:44.167 a 14:58.917

**Volumen derivado de TC.** Usá la geometría conocida para ubicar una rama en la figura 6. Explicá la adquisición y la selección de estructuras.

**Voz de la clase.** «En otra pieza, los investigadores usaron contraste y tomografía. En los cortes separaron algunas estructuras y las reunieron en tres dimensiones. Seguí la banda rosada que acompaña a una costilla.»

**Prueba sin voz.** El rosa pertenece a la representación. Evitá presentar el volumen como observación directa de sangre viva.

**Qué permite afirmar.** Estudio anatómico con contraste y segmentación en MIMICS. La foto, la TC y el atlas no están registrados en un mismo paciente.

Figura 6 de Spindler en la vista vecina. [Spindler y cols. · Contraste y reconstrucción de tomografía · Fig. 6 y métodos · CC BY 4.0](https://journals.publisso.de/en/publisso_gold/export/pdf/article/934/iprs000111.pdf#page=6)

Ruta de regreso en el curso · `bypass mamaria`, frase 2. En el código · `AtlasPared::Interna, índice 7`.

## Vista 9

**La división del esternón** · ¿El corte atraviesa las dos arterias?

`bypass pared 9` · Clase 01:50.292 a 02:05.750 · Película 14:58.917 a 15:14.375

**Dos caras de la pared.** Relacioná el trazo central del esternón con las arterias profundas que quedan lateralmente. Mostrá el instrumento y el tejido en el mismo instante.

**Voz de la clase.** «Volvemos al frente del pecho. La sierra se muestra al costado. Seguí en ambas vistas la línea que divide el hueso. Pasa entre las dos arterias principales. Aun así, puede haber sangrado.»

**Prueba sin voz.** La línea media no está libre de vasos pequeños. No presentes la toma como territorio sin sangrado.

**Qué permite afirmar.** La sierra es una referencia visual. El plano muestra relaciones anatómicas y no fija profundidades ni márgenes de seguridad.

Referencia tridimensional en el mismo reloj. [Cleveland Clinic · Esternotomía. Apertura del esternón y riesgos](https://my.clevelandclinic.org/health/treatments/24016-sternotomy)

Ruta de regreso en el curso · `bypass esternon`, frase 3. En el código · `AstraAccesoTorax::Construir, etapa 6`.

## Vista 10

**La pared se mueve en conjunto** · ¿Qué se desplaza al abrir el pecho?

`bypass pared 10` · Clase 02:05.750 a 02:19.500 · Película 15:14.375 a 15:28.125

**Apertura sincronizada.** Seguí palas, bordes del hueso y anillos vasculares en el mismo reloj. Mantené la referencia interior mientras cambia la separación.

**Voz de la clase.** «Las palas del separador sostienen los dos bordes. Mirá los anillos en la vista interior. Cuando las costillas y el esternón se apartan, las arterias se desplazan con la pared.»

**Prueba sin voz.** La raíz superior permanece localizada y el corredor se desplaza con la pared.

**Qué permite afirmar.** Los dos encuadres comparten el instante de apertura. La deformación muestra las conexiones y no estima fuerzas sobre los tejidos.

Referencia tridimensional en el mismo reloj. [Cleveland Clinic · Esternotomía. Apertura del esternón y riesgos](https://my.clevelandclinic.org/health/treatments/24016-sternotomy)

Ruta de regreso en el curso · `bypass separador`, frase 2. En el código · `AstraAccesoTorax::Construir, etapa 2`.

## Vista 11

**El hueso también sangra** · ¿De dónde sale sangre si los troncos quedan a los lados?

`bypass pared 11` · Clase 02:19.500 a 02:33.917 · Película 15:28.125 a 15:42.542

**Del borde marcado al poro.** Enganchá la ampliación al círculo de la cara posterior. Compará corticales externas y trama interior.

**Voz de la clase.** «Acercate al borde que rodea el anillo. Entre dos capas compactas hay una red de hueso esponjoso. En sus espacios hay médula y vasos. Al dividir el hueso, algunos quedan abiertos.»

**Prueba sin voz.** La sangre de este detalle sale del borde óseo. La red de la dermis se estudia en otra ampliación.

**Qué permite afirmar.** El interior del hueso es una reconstrucción de su arquitectura. Los puntos de sangrado son ejemplos y no predicen una pérdida de sangre.

Referencia tridimensional en el mismo reloj. [Hemostasia de los bordes del esternón · Wound Healing Complications After Sternotomy · 2024](https://pubmed.ncbi.nlm.nih.gov/39685889/)

Ruta de regreso en el curso · `bypass piel`, frase 22. En el código · `AstraAccesoTorax::PielTorax, índice 2`.

## Vista 12

**Controlar y volver a mirar** · ¿Cómo se distingue el control de una simple limpieza?

`bypass pared 12` · Clase 02:33.917 a 02:47.792 · Película 15:42.542 a 15:56.417

**Mismo borde y misma fuente.** Mostrá contacto de la gasa, cambio del campo visible y observación posterior. Conservá los puntos de referencia de la vista anterior.

**Voz de la clase.** «En esta recreación la gasa presiona el borde y recoge sangre. Cuando se retira, mirá si aparece sangre nueva. Limpiar lo que había y frenar su salida son dos cosas distintas.»

**Prueba sin voz.** El aspecto momentáneamente despejado no confirma control mantenido. Volvé a observar la fuente.

**Qué permite afirmar.** El modelo representa un ejemplo de presión y revisión local. No prescribe una técnica ni estima tiempos clínicos.

Referencia tridimensional en el mismo reloj. [American Association for Thoracic Surgery · Exposición y hemostasia del esternón](https://www.aats.org/tsra-primer-setting-up)

Ruta de regreso en el curso · `bypass piel`, frase 24. En el código · `AstraAccesoTorax::PielTorax, índice 3`.

## Vista 13

**El límite de la apertura** · ¿También se abre el corazón?

`bypass pared 13` · Clase 02:47.792 a 03:01.417 · Película 15:56.417 a 16:10.042

**Final del acceso.** Identificá por separado el borde abierto de la pared, la envoltura del corazón y el órgano.

**Voz de la clase.** «Volvé a mirar el espacio central. La superficie clara que ves ahora es el pericardio, la envoltura del corazón. En este momento de la reconstrucción, esa envoltura sigue cerrada.»

**Prueba sin voz.** El estudiante puede indicar qué plano se abrió y cuál conserva su continuidad.

**Qué permite afirmar.** Se ilustra una secuencia de acceso posible. La elección de la vía y el orden de las maniobras varían.

Referencia tridimensional en el mismo reloj. [Cleveland Clinic · Esternotomía. Apertura del esternón y riesgos](https://my.clevelandclinic.org/health/treatments/24016-sternotomy)

Ruta de regreso en el curso · `bypass separador`, frase 5. En el código · `AstraAccesoTorax::PielTorax, índice 4`.

## Vista 14

**El origen de la mamaria izquierda** · ¿Por dónde entra la sangre?

`bypass pared 14` · Clase 03:01.417 a 03:13.792 · Película 16:10.042 a 16:22.417

**Origen en la subclavia.** Seguí 893 hacia arriba bajo la clavícula 565. Hacé coincidir el círculo superior con el nacimiento en 1291.

**Voz de la clase.** «Volvamos a la pared antes de mover la arteria. Seguila hacia arriba en el modelo. Nace de la subclavia izquierda, una arteria más gruesa que pasa bajo la clavícula.»

**Prueba sin voz.** Dejá el arco y la primera costilla como referencias al volver al conjunto. La fotografía vecina enseña otro nivel.

**Qué permite afirmar.** Se muestra la anatomía elegida para este caso. Existen variantes del origen y del trayecto de estas arterias.

Figura 1 de Spindler en la vista vecina. [Paliouras y cols. · Anatomía de ambas torácicas internas en 50 cadáveres · Ann Transl Med, 2015](https://atm.amegroups.org/article/view/7747/html)

Ruta de regreso en el curso · `bypass mamaria`, frase 3. En el código · `AstraQuirofano::Trayecto, fase 6 → 7`.

## Vista 15

**La pared ya tenía ese vaso** · ¿Por qué hay que liberar las ramas?

`bypass pared 15` · Clase 03:13.792 a 03:28.125 · Película 16:22.417 a 16:36.750

**Volver al estado previo.** Recuperá los contactos de la mamaria con la pared antes de moverla. Hacé visible una rama en el campo de trabajo.

**Voz de la clase.** «Antes del puente la sangre bajaba por la mamaria y se repartía por sus ramas. Cada rama conecta la arteria con tejidos vecinos. Para poder mover el vaso hay que tener en cuenta esas conexiones.»

**Prueba sin voz.** El estudiante reconoce en esta vista el vaso que ya vio junto al esternón.

**Qué permite afirmar.** Las flechas negras pertenecen a la figura publicada. La animación del flujo resalta la dirección sin representar una velocidad medida.

Figura 2 de Spindler en la vista vecina. [Spindler y cols. · Troncos y ramas de las arterias torácicas internas · Fig. 2 · CC BY 4.0](https://journals.publisso.de/en/publisso_gold/export/pdf/article/934/iprs000111.pdf#page=4)

Ruta de regreso en el curso · `bypass mamaria`, frase 4. En el código · `AstraQuirofano::Trayecto, fase 7 → 8`.

## Vista 16

**Una rama y el tronco** · ¿Qué queda separado?

`bypass pared 16` · Clase 03:28.125 a 03:43.042 · Película 16:36.750 a 16:51.667

**Rama lateral y tronco principal.** Mostrá la rama que cambia, su origen y la continuidad del tronco. Conservá el tejido al que pertenecía.

**Voz de la clase.** «Observá la rama lateral. En el modelo aparecen dos pequeños cierres. Al separarse la rama entre ellos, el tronco principal sigue entero. El equipo vigila que los extremos no sangren.»

**Prueba sin voz.** Una rama pequeña y el extremo superior del injerto tienen funciones distintas. El origen superior queda unido.

**Qué permite afirmar.** La disposición de los cierres es un ejemplo gráfico. Hay distintas formas de controlar las ramas. La fotografía no es de una operación.

Figura 5 de Spindler en la vista vecina. [American Association for Thoracic Surgery · Preparación de la mamaria y destino del injerto](https://www.aats.org/tsra-primer-mammary-takedown-saphenous-vein-harvest-and-targets)

Ruta de regreso en el curso · `bypass mamaria`, frase 5. En el código · `AstraQuirofano::Trayecto, fase 8 → 11`.

## Vista 17

**Un extremo que puede moverse** · ¿Qué parte cambia de sitio?

`bypass pared 17` · Clase 03:43.042 a 03:55.250 · Película 16:51.667 a 17:03.875

**Dos posiciones del mismo objeto.** Mantené la posición anterior como referencia claramente separada. En el plano principal seguí la punta móvil.

**Voz de la clase.** «Ahora mirá la parte inferior. Al separarla queda un extremo que puede moverse. El anillo de la derecha te recuerda en qué zona de la pared se encontraba antes.»

**Prueba sin voz.** No deben verse dos mamarias izquierdas físicas simultáneas en el mismo estado.

**Qué permite afirmar.** El sitio del extremo es orientativo. La geometría anterior se conserva para poder comparar el origen del conducto.

Referencia tridimensional en el mismo reloj. [Ministerio de Sanidad de España · Manual de procedimientos, 2022 · Derivación coronaria con mamaria interna](https://www.eciemaps.sanidad.gob.es/assets/documentationTab/normativaAccesibleProcedimientos2022.html)

Ruta de regreso en el curso · `bypass mamaria`, frase 7. En el código · `AstraQuirofano::Trayecto, fase 11 → 12`.

## Vista 18

**La entrada sigue conectada** · ¿De dónde vendrá la sangre del puente?

`bypass pared 18` · Clase 03:55.250 a 04:08.458 · Película 17:03.875 a 17:17.083

**Trayecto hacia arriba.** Recorré desde la punta móvil hasta la raíz y la subclavia. Permití identificar la clavícula y el arco.

**Voz de la clase.** «Subí desde el extremo marcado hasta la subclavia. En este tipo de puente se conserva esa unión superior. Por ahí va a seguir entrando sangre, aunque cambie su destino.»

**Prueba sin voz.** La sangre entra desde arriba. El estudiante puede indicar el extremo que se conserva sin oír la voz.

**Qué permite afirmar.** Es un injerto arterial que conserva su origen. Otros tipos de injerto pueden necesitar una conexión diferente.

Figura 1 de Spindler en la vista vecina. [Ministerio de Sanidad de España · Manual de procedimientos, 2022 · Derivación coronaria con mamaria interna](https://www.eciemaps.sanidad.gob.es/assets/documentationTab/normativaAccesibleProcedimientos2022.html)

Ruta de regreso en el curso · `bypass mamaria`, frase 6. En el código · `AstraQuirofano::Trayecto, fase 12 → 13`.

## Vista 19

**De la pared al corazón** · ¿Cómo llega hasta la coronaria?

`bypass pared 19` · Clase 04:08.458 a 04:21.833 · Película 17:58.583 a 18:11.958

**Cambio de territorio.** Seguí el mismo extremo hacia la cara anterior del corazón. Identificá la descendente anterior antes de acercarte.

**Voz de la clase.** «Volvemos a colocar el corazón en el modelo. El extremo libre de la mamaria se dirige a una arteria que corre sobre la superficie del corazón. Se llama descendente anterior.»

**Prueba sin voz.** Evitá hacer aparecer un segmento de injerto colocado sobre una coronaria sin recorrido de llegada.

**Qué permite afirmar.** Los dos puntos de vista son opuestos. El anillo en la vista interior indica la antigua posición del extremo móvil.

Referencia tridimensional en el mismo reloj. [Ministerio de Sanidad de España · Manual de procedimientos, 2022 · Derivación coronaria con mamaria interna](https://www.eciemaps.sanidad.gob.es/assets/documentationTab/normativaAccesibleProcedimientos2022.html)

Ruta de regreso en el curso · `bypass conducto`, frase 4. En el código · `AstraQuirofano::Trayecto, fase 13 → 14`.

## Vista 20

**Más allá del estrechamiento** · ¿Por qué se unen en ese lugar?

`bypass pared 20` · Clase 04:21.833 a 04:35.333 · Película 18:11.958 a 18:25.458

**Lesión y objetivo.** Mostrá la placa y recorré la luz coronaria hacia el tramo de salida. Con dos marcas distintas separá obstrucción y unión.

**Voz de la clase.** «Buscá la placa en la pared de la coronaria. Reduce el espacio por el que pasa la sangre. El puente llega a un tramo situado después de ese estrechamiento, siguiendo el sentido del flujo.»

**Prueba sin voz.** La lesión queda antes del encuentro al avanzar por la coronaria nativa.

**Qué permite afirmar.** La estrechez es ilustrativa. No representa un grado medido de obstrucción ni determina una indicación clínica.

Referencia tridimensional en el mismo reloj. [Ministerio de Sanidad de España · Manual de procedimientos, 2022 · Derivación coronaria con mamaria interna](https://www.eciemaps.sanidad.gob.es/assets/documentationTab/normativaAccesibleProcedimientos2022.html)

Ruta de regreso en el curso · `bypass conducto`, frase 6. En el código · `AstraQuirofano::Trayecto, fase 14 → 16 con ajuste de hilo`.

## Vista 21

**La unión de los dos vasos** · ¿Para qué sirve la sutura?

`bypass pared 21` · Clase 04:35.333 a 04:46.875 · Película 20:29.375 a 20:40.917

**Bordes unidos y luz.** Fijá ambos bordes en el plano común, mostrá el hilo y abrí un corte virtual sobre la misma zona.

**Voz de la clase.** «En el detalle, el hilo mantiene juntos los bordes de las dos aberturas. Así queda un paso interno entre los vasos. A esa unión se le llama anastomosis.»

**Prueba sin voz.** Terminada la unión, el borde distal comparte el movimiento de la coronaria. El hilo solo no explica el nuevo paso.

**Qué permite afirmar.** La amplitud, los puntos y el tiempo de la unión están simplificados para visualizar su continuidad.

Referencia tridimensional en el mismo reloj. [Ministerio de Sanidad de España · Manual de procedimientos, 2022 · Derivación coronaria con mamaria interna](https://www.eciemaps.sanidad.gob.es/assets/documentationTab/normativaAccesibleProcedimientos2022.html)

Ruta de regreso en el curso · `bypass union`, frase 1. En el código · `AstraQuirofano::Trayecto, fase 17,482 → 18,645`.

## Vista 22

**Una nueva vía de entrada** · ¿Qué cambió después del puente?

`bypass pared 22` · Clase 04:46.875 a 05:00.750 · Película 21:39.333 a 21:53.208

**Vista local y recuadro anterior.** Mostrá la coronaria original y el injerto en la ampliación. Al mismo tiempo, en el recuadro seguí desde la subclavia hasta el corazón.

**Voz de la clase.** «La placa sigue en su lugar. Lo que cambió es el camino. Ahora la sangre puede venir desde la subclavia, bajar por la mamaria y entrar en la coronaria más allá de la placa.»

**Prueba sin voz.** La raíz aparece a la derecha del eje anatómico en la vista frontal. Repetí la vista 2 y explicá el cambio de observador.

**Qué permite afirmar.** El movimiento de los marcadores representa el recorrido. La permeabilidad de un injerto real requiere comprobaciones clínicas.

Referencia tridimensional en el mismo reloj. [MedlinePlus · Cirugía de revascularización coronaria](https://medlineplus.gov/spanish/ency/article/002946.htm)

Ruta de regreso en el curso · `bypass dos_vias`, frase 1. En el código · `AstraQuirofano::Trayecto, fase 18,645 → 20,635 y recuadro 22`.
