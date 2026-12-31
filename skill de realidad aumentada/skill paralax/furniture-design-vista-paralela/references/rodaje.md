# Rodaje de la cocina de Casa 7

## Mandos en la misma ventana

Entrar a Ensamblaje con la cocina seleccionada, en vista de casa y con la caminata desactivada. Un clic en el modelo abre el módulo. Dentro, seleccionar el frente del cajón para examinar el conjunto o la tabla que interesa. Mayús + clic entra en la pieza. Leer el identificador de la ruta superior.

| Objetivo | Mando |
| --- | --- |
| Modelo, plano, medidas 3D | 0, P, M |
| Interior, explosión, uniones | I, X, U |
| Armar y reproducir o pausar | A y Espacio |
| Paso anterior o siguiente | Re Pág y Av Pág |
| Elegir una de seis cámaras | 1 a 6 |
| Guardar la cámara actual en una posición | Mayús + 1 a 6 |
| Activar la segunda vista, asignarla e intercambiar | B, Ctrl + 1 a 6, Tab |
| Material de la superficie y material siguiente | F y N |
| Comprobar recorrido, mover el mecanismo | V y E |
| Encuadrar o subir un nivel | Inicio o Esc |

Los seis puestos iniciales de la referencia corresponden a perspectiva, frente, planta, lateral, fijación y reverso. Conservar el mecanismo en el encuadre durante todo su recorrido, incluida la posición extrema. El cambio de encuadre pertenece al nivel actual. La elección de una pieza desde el plano o desde la explosión debe llevar al mismo identificador.

## Referencia que se aprobó

| Tiempo | Toma | Qué tiene que quedar claro |
| --- | --- | --- |
| 0:00 | comedor | La ubicación del esquinero a la izquierda de la campana. |
| 0:11 | entrar | El objeto bajo el cursor se convierte en el área de trabajo y conserva sus 13 piezas. |
| 0:22 | cotas | Intercambio de vista oblicua y planta. Las cotas siguen al módulo. |
| 0:34 | abrirplano | Planta, alzado, lista de piezas e interior del mismo esquinero. |
| 0:44 | separar | Selección directa de la base KC07-005 en el despiece. |
| 0:56 | contorno | Una L de seis vértices y 15 mm de espesor. |
| 1:08 | montarbase | Entran la base y el costado que la recibe. |
| 1:19 | taladro | Tornillo de 3,5 × 40 mm centrado en el canto. |
| 1:23 | armado | Respaldos, costado, tapa, apoyos y entrepaño. |
| 1:39 | colocar | Presentación en los muros. El eje sube 32 mm para librar el entrepaño. |
| 1:50 | placa | Placa a 37 mm del frente y fijaciones separadas 32 mm. |
| 2:01 | hoja | Montaje por el reverso, retirada de la herramienta y cierre. |
| 2:12 | perforar | Centros de las tres cazoletas de 35 × 12 mm. |
| 2:24 | cruce | El tirador de KC07-128 cruzaría KC07-135 en la primera muestra de 47,50° si la 135 está abierta a 85°. La orden se deniega y la 128 sigue a 0°. |
| 2:45 | recorrido | Con la 135 cerrada, la 128 abre hasta 85°. La menor separación muestreada es de 3,29 mm entre brazo y costado. |
| 3:01 | ambas | Abrir primero 128 y después 135. Cerrar en orden inverso. |
| 3:14 | volver | Los 8,5 mm de retiro de la cornisa frente a la puerta y el acabado al volver. |
| 3:27 | cajonera | Seleccionar el mueble a la derecha del horno y entrar en KC07-053. |
| 3:40 | guias | Seguir las tres etapas de la guía durante los 550 mm de recorrido. |
| 3:55 | vitrina | Acercamiento a la torre y selección de KC07-118. |
| 4:06 | materiales | Ficha del vidrio fd-3c3d995cc4fe y del marco fd-85f63ccaf125. |
| 4:21 | salida | Reflejo móvil durante la apertura, cierre y regreso al comedor. |

Estos son tiempos aproximados del ejemplo. La narración y los valores exactos del ensayo están en el registro. Recalcular medidas, ángulos y pasos tras cada edición. Para la fachaleta satinada consultar la ficha fd-c9450ef7c366 y sus componentes.

## Leer el guion y las cámaras

Desde la carpeta de esta skill, con Python 3, el lector consulta [el registro compacto](casa-7.json) y comprueba la reconstrucción de cada toma. No ejecuta acciones del CAD.

```powershell
C:\Python313\python.exe -B scripts\tomas.py
C:\Python313\python.exe -B scripts\tomas.py --toma cruce
C:\Python313\python.exe -B scripts\tomas.py --toma cruce --cuadro 308
C:\Python313\python.exe -B scripts\tomas.py --video "$env:USERPROFILE\Videos\chat gpt\Furniture Design\Casa 7.mp4" --aprobado
```

Usar `--toma guias --emitir` para alimentar un adaptador por salida estándar con una orden JSON por cuadro. La opción `--video` sin `--aprobado` revisa la estructura de otra entrega. La firma exacta solo sirve para la referencia original.

- Cada toma conserva el texto de voz, el primer cuadro global, el número de cuadros, las lecturas de estado y los cambios sucesivos. El reloj de entrega avanza a 30 fps. `t` es el tiempo normalizado del montaje, independiente de la reproducción de la película.
- `cam` y `paralelo.optica` usan el objetivo XYZ relativo al centro del mueble en mm, distancia en mm, orientación y elevación en grados y focal en mm. El desplazamiento de la cámara cambia la perspectiva. Conservar un punto de referencia durante el acercamiento.
- `paralelo.ordenes` describe la selección y el nivel de trabajo. Los valores de `puntero` están normalizados. Si cambian el tamaño de ventana o la geometría, volver a proyectar la pieza y comprobar la selección contra `esperar`.
- `paralelo.antes` establece los estados previos y `mates` contiene las consignas del cuadro. Los números de pieza de las órdenes son índices locales desde cero. La tabla `piezas` identifica el código correspondiente de la referencia. Resolver de nuevo el índice por identidad al cambiar de proyecto. Lo mismo vale para los pasos globales de la agenda.
- Las órdenes de captura son datos del banco de ensayo. Los mandos de la aplicación se implementan en `ModoCorteCnc.cpp`, `AccionesEnParalelo.inl`, `TeclasEnParalelo.inl` y `VistaParalela.inl`. La reproducción programática requiere el adaptador del banco. Las funciones de medición del banco permanecen fuera del ejecutable de uso diario.

## Grabar y verificar

1. Guardar las vistas anteriores y la identidad de la referencia. No modificar los mundos, los modelos maestros ni la cocina 13. Para esta serie, revisar las reglas de carpintería de `liam-cad-cocinas-fabricables` y la guía `rag/cocinas-esquineros-y-herrajes.md` en la solución.
2. El banco de este rodaje se conserva en `%USERPROFILE%\Documents\Codex\2026-12-26\tu\work\serie`. Consultar `peliculaVista.py` para los movimientos, `salaAmbiente.py` para proyectar las cartelas desde el CAD, `vozParalela.py` para la locución, `rodajeVista.py` para las tomas, `tomasVidrio.py` y `conducto.py` para la transmisión y `entregaParalela.py` para el cotejo. Recalcular una agenda nueva si se han movido los anclajes. Usar una sola instancia privada a la vez.
3. Mostrar el mismo render del CAD con el mueble real. En esta película los planos 3D se capturaron con MSAA 4× y los planos 2D en resolución nativa. Mantener materiales, caras, mecanismos y la profundidad entre objetos. Seguir el tornillo antes de entrar, durante el asiento y al retirar la herramienta. Anclar las etiquetas con la matriz de cada fotograma.
4. La voz sintética en español se preparó con Piper local. Explicar en frases breves qué se está viendo y por qué pasa o se bloquea. Sincronizar el instante crítico con la medida. Usar solo cifras procedentes del ensayo y distinguir la primera muestra de cruce del mínimo de toda la trayectoria.
5. Transmitir a FFmpeg sin volcar imágenes crudas. Referencia de grabación de 1920 × 1080, 30 fps, H.264 CRF 11, BT.709, audio AAC de 48 kHz, capítulos y subtítulos seleccionables. Acoplar las tomas ya comprimidas sin recomprimirlas. Revisar encuadres, lectura de rótulos, sincronía, ausencia de errores al decodificar y posición al volver.
6. Confirmar el resultado desde el destino. Conservar una sola asignación física del video en NTFS cuando ambas rutas estén en el mismo volumen y los archivos vayan a permanecer intactos. Para editar una nueva versión escribirla en un archivo independiente. Aplicar la higiene de disco del proyecto a los intermedios propios ya verificados.
