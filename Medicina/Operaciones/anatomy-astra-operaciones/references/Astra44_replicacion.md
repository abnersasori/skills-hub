# Repetir el caso en otra edición o en otro chat

**Ficha portátil de la nota Astra44 de la solución.** El método de la edición 08 documentaba la aplicación 07. La skill actual añade el campo de la aplicación 09 y conserva las referencias históricas. Para volver a un plano, usá primero identidad de lección, título de frase y figura. Al cambiar de versión, verificá otra vez el número y el tiempo.

## Recuperar el punto de partida

1. En [pared.json](pared.json), buscá el identificador de lección `pared`, versión `1.0`. El segundo elemento de `planos` lleva el ID `pared_02`, el título «La cara profunda del pecho» y el número de figura 1. La frase 2 empieza a los 12,792 s del reloj local, redondeado a milésimas.
2. Abrí [la captura](../assets/vistas/02.jpg) y [la fotografía publicada](../assets/disecciones/to01.png). Contrastá la posición del esternón y la cara de la pared. Conservá como control la imagen del [recuadro frontal](../assets/vistas/22.jpg). El vaso relevante es el 893, con origen 1291. El 884 controla la posibilidad de cambio de lado.
3. El acceso histórico es `bypass pared 2`. Para comparar la [clase corta y el montaje de 45:10](planos-y-tiempos.md), indicá cuál se está reproduciendo. Para la pared también podés comprobar `python -B -X utf8 scripts/consultar.py --tiempo 00:13 --edicion pared`.
4. En una instalación real, pausá la escena de origen. Registrá título, instante, cámara, zoom, selección y pausa. Abrí el destino por F4, comprobá el título y la figura y regresá con el control de vuelta a la cirugía. Capturá los tres estados sin sobrescribir los de una edición previa. Si no están disponibles, declaralo.

| Edición y ámbito | Evidencia disponible | Hasta dónde llega |
|---|---|---|
| 07, capítulo de la pared | [Capturas](atlas-visual.md), [datos de la lección](pared.json) e [informe de transferencia](contrato-y-pruebas.md) | Permite reconocer el capítulo y su orientación. |
| 09, prueba nativa del programa | El ensayo automatizado verificó navegación y geometría de los 22 planos de pared. La prueba de retorno desde el separador comprobó reloj, orientación, zoom y pausa. | Es una prueba de funcionamiento. La secuencia visual completa de tres capturas de F4 para `pared_02` sigue pendiente. |
| 09, exploración de Campo | [Cubierta](../assets/campo/cubierto.png), [separación](../assets/campo/apartado.png) y [Atlas](../assets/campo/atlas.png) | Son tres estados del tejido del campo, distintos de la secuencia anterior. |

El identificador de la aplicación en el registro histórico de la lección no reemplaza la huella del ejecutable instalado. En la solución, el informe `Documentacion/Operacion/Astra45_control.json` conserva los resultados de las pruebas de Campo 09.

## Prueba que no necesita la instalación

En un chat sin historial, adjuntá el ZIP completo y pedí lo siguiente.

> A partir de las fotos de esta carpeta, elegí una estructura que se vuelva difícil de distinguir al reponer la grasa. Mostrá qué la sostiene, qué parte podés seguir, qué esperarías encontrar al apartar la cubierta y qué fuente te haría cambiar de opinión. Repetí la explicación en otro órgano.

Una respuesta útil nombra al menos una figura, distingue la cara de observación de la lateralidad del paciente y propone una prueba de retorno. Si solo describe el color o la forma, pedí que explique la continuidad con una estructura vecina.

[Cómo estudiar la pared](Astra43_pared.md) · [Cómo consultar el banco](campo-y-evidencia.md) · [Volver a la skill](../SKILL.md)
