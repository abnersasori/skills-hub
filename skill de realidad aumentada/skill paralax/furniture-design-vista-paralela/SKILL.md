---
name: furniture-design-vista-paralela
description: Reproducir el flujo aprobado de Casa 7 en Furniture Design al filmar, revisar o implementar el montaje de una cocina. Usar para entrar desde la cocina realista al módulo, pieza o cajón en la misma ventana, medir, mostrar herrajes con dos cámaras, comprobar el contacto IPC y volver a la casa con narración y acercamientos.
---

# Furniture Design · Vista paralela

El usuario aprobó el recorrido de [Casa 7](<file:///~/Videos/chat%20gpt/Furniture%20Design/Casa%207.mp4>). Tomar como referencia la experiencia completa de la cocina Estilo E. Para una cocina distinta conservar su propio diseño, materiales, proporciones y mecanismos. La cocina café de Casa 13 permanece de solo lectura.

<!-- contexto-verificado:inicio -->

## Cómo comprobar el bloqueo cuando sólo ves una pieza

Con el CAD de uso diario, entrá en el módulo, elegí la hoja por código y registrá el ángulo de ambas hojas. Aislá una en pantalla y comprobá que la otra sigue en la escena y en el cálculo de contacto.

En el banco de Casa 7, `python scripts/tomas.py --toma cruce --cuadro 308` corresponde al cuadro global 4630. La selección es KC07-128, hay una pieza visible y 144 en la escena. KC07-135 sigue a 85°. El aviso señala un cruce a partir de la muestra de 47,50°. Ese ángulo se predijo durante la maniobra que se rechazó.

El CAD conserva el paso 1178 en los cuadros 4630, 4843 y 4938. La cámara cambia. Compará la pose del mecanismo y el reloj, pues una firma que incluya la cámara puede cambiar aunque las hojas estén quietas.

La toma de referencia retiene KC07-128 a 0°. La cifra de −0,8667 mm corresponde a la primera muestra de cruce pronosticada. El mínimo de −112,37 mm que muestra el aviso se refiere a todo el barrido previsto. El visor cambia de ángulo, pero la hoja bloqueada sigue quieta.

### Prueba para repetir

Para otra cocina, guardá el código, el UID y la pose antes y después del intento bloqueado. Volvé a la vista completa y verificá que las hojas conservan su posición. Si la aplicación no muestra el estado interno, identificá el ensayo como observación visual.

> El paquete no identifica una versión portátil del adaptador. `--emitir` por sí solo no ejecuta ni confirma la maniobra.

_Referencias del caso_  [rodaje.md](<references/rodaje.md>) · [casa-7.json](<references/casa-7.json>) · `Vista-paralela-Casa-07.json` · `Angulos-Casa-07.csv`

<!-- contexto-verificado:fin -->

## Qué mejora en una cocina

**Profundidad y acceso.** El paralaje es el desplazamiento aparente entre lo cercano y lo lejano al cambiar de posición. Acercarse de lado permite distinguir si la punta del taladro tiene espacio detrás de una balda. En Casa 7 se subió el anclaje 32 mm para que el entrepaño dejara paso.

**Comprensión del armado.** Desde la cocina se elige el esquinero. La planta muestra por qué la base en L sale de una sola tabla de 15 mm. La otra cámara muestra dónde entra el tornillo. Se puede seguir una pieza, armar el módulo y volver al conjunto con la misma selección.

**Prevención de choques.** Una puerta puede estar fuera de la pantalla y seguir en el recorrido de un tirador. En Casa 7, si la 135 ya está abierta a 85°, el tirador de la 128 cruzaría la hoja a los 47,5°. El programa conserva la posición inicial. Se pueden abrir las dos comenzando por la 128 y cerrarlas en orden inverso.

**Continuidad del acabado.** Al volver se ven el mismo frente, las molduras y los reflejos del vidrio. La ficha vincula cada superficie a su material. Se puede comprobar si el mueble armado consigue el aspecto de la casa original.

## Entrar en el conjunto

1. Confirmar la ruta del acceso directo de Furniture Design y la referencia de cocina activa. Seguir la higiene de disco del proyecto. Para una grabación en segundo plano usar el escritorio privado del banco, comprobar el PID y mantener el foco del usuario.
2. Empezar en la vista realista de la cocina completa. Acercar físicamente la cámara a la unión. Dejar en cuadro la pieza vecina que explica dónde está el punto crítico. Mostrar el cursor, la identificación y el clic sobre el mueble real.
3. El módulo ocupa la misma superficie de trabajo. Conservar la cocina en memoria, su cámara, reloj, selección y relaciones físicas. Desde el módulo entrar en la pieza o en el cajón. En cada nivel conservar las herramientas pertinentes y el camino de regreso. Al volver, restituir el encuadre anterior.
4. Combinar una vista oblicua con una segunda cámara de planta, frente, reverso o fijación. Intercambiarlas para explicar la profundidad. Mostrar el plano, las cotas 3D, el interior y el despiece. Elegir la pieza desde la explosión y reproducir su armado individual con los apoyos imprescindibles. Luego volver al módulo y situarlo en la casa.
5. Mantener la misma geometría, mapas, rugosidad, metal, transparencias, proyección de reflejos, iluminación y sombras en todas las escalas. Comprobar en particular vidrio, latón, fachaleta, molduras y herramienta. El contexto oculto sigue contribuyendo a la luz del objeto. En montaje parcial, descontar la huella de muebles aún ausentes. Comparar cámaras iguales en capturas sin pérdida.

## Mostrar cómo funciona

- Seguir el instante de cada unión. Acercar la cámara al tornillo y su receptor antes de apretar. Mostrar placa, brazo, cazoleta o mordaza, guía fija, intermedia y móvil según corresponda. Comprobar el acceso de la herramienta y su retirada.
- Mostrar cómo se forma el rincón. Si corresponde al módulo, abrir el plano y enseñar el contorno en L de una sola pieza, su espesor y sus apoyos. Conservar la moldura visible y quitar la huella de un tirador desplazado.
- Barrer tanto la apertura como el cierre con el modelo completo y los vecinos en estados críticos, aun si la pantalla muestra una sola tabla. Distinguir el contacto de montaje previsto, la falta de holgura y la penetración. Ante una trayectoria bloqueada mostrar la alerta, la pareja y el punto medido antes de aplicar el movimiento. Enseñar a continuación la secuencia admitida.
- Narrar en español lo visible, la causa y la medida. Indicar qué roza o qué deja paso y por qué. Diferenciar un cruce previsto de una colisión ejecutada. Presentar las cifras como mediciones de ese modelo. La fatiga y la carga requieren comprobaciones adicionales.
- Regresar al mismo punto de la cocina y cerrar el mecanismo. Comprobar que el mueble y el resto de la casa conservan los detalles y las posiciones que les corresponden.

## Dirección multi-cámara en tiempo real (varias cámaras y tomas simultáneas)

En un motor 3D o Cinema Studio tenés la ventaja de crear cuantas cámaras sincronizadas necesités sobre el **mismo reloj físico `t`** (2, 3, 10 o hasta 100 cámaras virtuales), en lugar de quedarte en una sola vista:

- **Tomas simultáneas siguiendo elementos distintos:** podés asignar una cámara fija al conjunto completo, otra siguiendo un eje o mecanismo en movimiento, otra en planta `90°`, otra siguiendo otra pieza o punto de contacto y otra con **Rayos X / visibilidad selectiva** para ver el interior sin cortar la acción.
- **Cambio, ajuste y visibilidad en tiempo real:** aprovechá la dirección en vivo para cambiar qué cámara está activa o en vista principal, ajustar sus encuadres y ángulos sobre la marcha y activar o desactivar la visibilidad de cada cámara, carcasa o capa en el mismo instante `t`.

## Repetir una toma y entregarla

Consultar [operación y controles](references/rodaje.md) para los mandos reales, el método de captura, los tiempos y las pruebas. Usar [el lector de tomas](scripts/tomas.py) para consultar el registro de cámaras y consignas de Casa 7 sin cargarlo completo en el chat. Adaptar cada objetivo y cada paso al módulo actual.

Guardar la película solicitada en la carpeta de Videos del usuario, dentro de `chat gpt\Furniture Design`, con el nombre `Casa N.mp4` si está libre. Verificar imagen, voz, subtítulos, capítulos, alertas, regreso y lectura desde el destino. Conservar la referencia aprobada. Si el destino ya contiene otra película, preservar ambas.
