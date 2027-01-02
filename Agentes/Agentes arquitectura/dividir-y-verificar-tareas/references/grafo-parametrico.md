# Grafo de diseño con Qwen local

En Skills Hub, elegí **Agentes → Agentes arquitectura → Usar Qwen → Grafo de diseño**. Adjuntá una planta PNG [compatible](vivienda.md). Si dejás «Qwen» en todos los controles, el modelo decide la dirección a partir del pedido. Podés fijar una prioridad espacial, una familia de materiales, la iluminación y una reserva de segundos. En la misma pestaña, **Ver grafo** abre el archivo local del trabajo. Actualizá la página para leer el último avance guardado.

## Conservar instrucciones del cliente

En Grafo de diseño podés activar **Respetar criterios del texto** y pulsar **Ver lectura** antes de iniciar. El lector reconoce prioridades, familias de materiales, iluminación, ambiente focal y reserva de tiempo. El panel y la receta tienen prioridad sobre las coincidencias del texto. Al comenzar una nueva prueba, el control se reinicia desactivado. En ese estado Qwen elige cada criterio abierto. Usá la [guía de portabilidad](portabilidad.md) para repetir ambos modos sin Skills Hub.

## Cómo organizar una vivienda

1. Conservá la orden del cliente. Una consulta breve completa los parámetros globales abiertos. El ambiente focal recibe más tiempo y la reserva protege el cierre. La variante de la biblioteca se deriva de su patrón mediante `actualizar`. Conservá el patrón inicial y su huella.
2. Elegí el primer mueble de cada ambiente y el ambiente de inicio. Cada ancla habilita las demás piezas de su habitación. A continuación, una consulta fija los objetivos locales abiertos. Los objetivos y el estilo orientan las elecciones dentro de los límites físicos del motor.
3. Trabajá sobre una pieza por vez. Para cada opción, el programa calcula cinco afinidades del grafo de distribución. Mezcla los pesos de la casa y el ambiente con `influencia` expresada en porcentaje. El valor inicial de 65 asigna el 65 % a la casa y el 35 % al ambiente. El menú contiene como máximo 5, 8 o 12 posiciones según el tiempo disponible. Se conserva diversidad de paredes. Decidí entre las posiciones mostradas, revisá tu propuesta y elegí la siguiente tarea habilitada.
4. Comprobá la circulación y el uso de los muebles. Verificá también el acceso a los integrados desde las demás zonas con las sillas desplegadas. Las pausas siguen la [regla de evidencia](pomodoro.md). La auditoría global del modelo conserva la última palabra.
5. Elegí las ocho superficies en cuatro pares. El filtro usa fichas completas de la biblioteca. El perfil de luz alimenta la estimación de iluminación de la escena y las sondas de los ambientes. Los lux son objetivos de diseño. Cada visor GLB puede iluminar el modelo de otra forma.
6. Entregá solo si el modelo supera la auditoría y la relectura del GLB. La ventana por consulta es de 2.048 tokens. La sesión dispone de 60 consultas y 600 segundos como máximo.

## Tiempo y prioridades

Se descuenta la reserva elegida de los segundos disponibles. Cada pieza pendiente del ambiente focal recibe peso 1,6 y el resto peso 1. El saldo se reparte en proporción a esos pesos antes de cada tarea. Las asignaciones son orientativas. La reserva guía las decisiones y el tamaño del menú, sin extender el reloj. El registro informa por separado el tiempo de inferencia para un mueble y el de la sesión completa.

Los pesos de circulación, ventana, alineación, servicio y privacidad son preferencias de diseño editables. El programa nunca actualiza los pesos internos de Qwen. Los límites de pared, barridos, conflictos, uso y accesos se aplican independientemente de la puntuación.

## Inspeccionar, variar y reutilizar

El gráfico muestra el estado de los nodos y sus dependencias. Pulsá un mueble para ver su consulta, la posición elegida y otras opciones de ese mismo estado. Al mover los controles se recalculan preferencias, presupuestos y listas de materiales en una vista previa. La distribución validada y las decisiones archivadas permanecen intactas.

**Exportar parámetros** guarda únicamente las preferencias. Para llevarlas a otra planta, elegí **Grafo de diseño → Receta…**, cargá el JSON y adjuntá otro PNG. Podés volver a delegar valores globales con «Qwen». Volvé a pulsar **Grafo de diseño** para restablecer todos los campos. La receta no contiene coordenadas, resultados ni el orden de los muebles. También se puede usar la consola.

```powershell
python -B scripts/qwen.py --modo grafo --adjunto plano.png --parametros parametros.json "Amueblá toda la casa. Priorizá los pasos y ubicá el sofá frente al televisor."
```

- `parametros.json` conserva la receta. `variante.json` conserva el grafo derivado.
- `grafo-parametrico.json` guarda las conexiones, las fuentes de cada decisión, el tiempo y las alternativas de cada nodo. `grafo-tareas.json` guarda la agenda de ejecución.
- `revisiones.json`, `auditoria.json`, `acabados.json` y `resultado.json` permiten comprobar objeciones, geometría, superficies y entrega. Las decisiones de programación previas se documentan por separado de las decisiones del modelo.
