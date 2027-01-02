# La pared del pecho y el origen del puente

**Ficha portátil del capítulo Astra43 de la solución.** Acompaña la clase de pared de la edición 07 y las pruebas de continuidad de Campo 09. Las películas y el ejecutable se guardan por separado. Desde el ZIP podés estudiar las capturas, las fuentes, los tiempos y la muestra de geometría.

## Reconocer la pared sin depender de un rótulo

En [la imagen inicial de la clase](../assets/vistas/02.jpg) la cámara mira desde el interior del tórax hacia delante. Localizá la pieza vertical clara en el centro, el esternón (506). A cada lado desciende una arteria. La lateralidad del modelo se verifica por la identidad del vaso y el origen en la subclavia correspondiente. La disección de [Spindler y colaboradores](../assets/disecciones/to01.png) da una referencia de forma. Carece de marcas explícitas de lado.

En la aplicación, probá los siguientes comandos en la barra de búsqueda. Son frases de la clase `pared`, con su propio reloj. Los títulos y las figuras ayudan a recuperar el destino si cambian las teclas.

| Comando completo | Qué comparar | Pregunta de control |
|---|---|---|
| `bypass pared 2` | [Plano interior](../assets/vistas/02.jpg) y esternón | ¿Dónde quedaría la cabeza y hacia dónde mira la cámara? |
| `bypass pared 7` | [Microdisección y rama](../assets/vistas/07.jpg) | ¿Qué parte del trayecto permanece apoyada? |
| `bypass pared 10` | [Pared abierta y entorno](../assets/vistas/10.jpg) | ¿Qué cambia de posición con la pared? |
| `bypass pared 11` | [Borde del esternón](../assets/vistas/11.jpg) | ¿La imagen pertenece al hueso o al tejido que lo cubre? |
| `bypass pared 14` | [Subclavia y origen](../assets/vistas/14.jpg) | ¿Qué referencia te permite distinguir el lado? |
| `bypass pared 18` | [Trayecto al corazón](../assets/vistas/18.jpg) | ¿Qué extremo se mantiene en su sitio? |
| `bypass pared 21` | [Unión en detalle](../assets/vistas/21.jpg) | ¿Dónde se comunican los vasos? |
| `bypass pared 22` | [Vista frontal y acercamiento](../assets/vistas/22.jpg) | ¿Podés seguir el recorrido de regreso hasta su origen? |

En el campo torácico de esta edición, `diseccion to02` amplía la relación entre la arteria y su vena. Para entender la cubierta, compará [TO03](../assets/disecciones/to03.jpg) y [TO04](../assets/disecciones/to04.jpg). Para seguir un vaso que se esconde detrás de grasa, abrí el [ejercicio del caso 9](casos-aislados.md).

## Qué se puede reproducir con el paquete

- [La ficha de pared](pared.json) contiene tiempos locales, preguntas, voz por frase, códigos de plano, fuentes y límites.
- [Los registros de captura](../assets/vistas/capturas.json) permiten distinguir el archivo original del JPEG que recibís. El instante de la captura dentro de una frase puede diferir del tiempo de comienzo de la frase.
- [La comparación de materiales](vista-material-y-apoyo.md) y el [gráfico de dispersión](../assets/vistas/dispersion.png) explican cómo ensayar relieve y brillo del tejido.
- [El ejemplo de geometría](reconstruir-en-unreal.md) especifica qué se puede repetir con las piezas de muestra y qué necesita el proyecto completo.

[Ver créditos de las figuras](fuentes-disecciones.md) · [Repetir la comprobación en otra edición](Astra44_replicacion.md)
