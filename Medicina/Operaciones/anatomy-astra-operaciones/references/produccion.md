# Producir una operación que se pueda explorar

## Contrato para cada paso

El punto de partida es una pregunta que el alumno pueda contestar señalando algo. Para programar la escena, anotá los campos de esta ficha en el formato de datos de la solución. Vinculá el registro a las piezas existentes y a la evidencia por identificador. Conservá la unidad de cada valor y su signo de referencia.

| Campo | Para qué sirve |
| --- | --- |
| Identidad | Órgano, procedimiento, etapa, pieza del atlas, lado de la persona y ancla en sus coordenadas. |
| Pregunta | Qué sabe el estudiante, qué necesita ver y qué término hay que definir primero. |
| Situación inicial | Función habitual, alteración observable, motivo de intervención, alternativas y límites del ejemplo. |
| Entradas | Estado anterior, variables con unidades, instante, instrumento y fuente. |
| Acción | Qué objeto se mueve, desde dónde, qué lo sostiene, qué se aparta, qué queda unido y qué contacto se ve. |
| Respuesta | Cambio local, salidas del modelo, órganos que dependen de ellas y retrasos esperados. |
| Observación | Cómo obtiene la señal el equipo, qué se mide, qué se calcula y qué solamente se ilustra. |
| Contraste | Una desviación, otra causa parecida, dato que las distingue y comparación contra el estado inicial. |
| Evidencia | Autor, método, población, figura o tabla, URL, derechos y motivo de la comparación. |
| Retorno | Escena, tiempo de voz, cámara, selección, etiquetas, controles, fase, pausa y punto desde el que se llegó. |

La navegación da acceso a función, enfermedad, farmacología, diagnóstico, análisis instrumental e historia cuando responden a la misma pregunta. Si un fármaco cambia una variable, indicá el mecanismo propuesto, la medida que se observó y qué parte del efecto sigue sin demostrarse. En el ejemplo de espasmo del injerto, una respuesta transitoria y el control posterior tienen momentos y alcances diferentes. El lector puede consultar `bypass espasmo`, `bypass nitrato` y `bypass reevaluacion`.

El grafo de conocimiento admite relaciones de ida y vuelta. El cálculo de un instante necesita un orden. Ejemplo de dependencia en el modelo de la clase.

```text
Estado previo y controles
    ├─ presión y resistencia de la vía nativa ───────┐
    └─ presión y resistencia del injerto ────────────┤
                                          nodo distal común
                                                  ↓
                                 reparto de caudales con signo
                                    ├─ sonda y curva simuladas
                                    └─ aporte al territorio
                                                  ↓
                              observación para el instante siguiente
```

Si el motor resuelve presiones y caudales simultáneamente, mantené esa resolución dentro del mismo nodo. Un enlace a un órgano distante puede indicar una hipótesis en vez de un número. Para pasar de flujo local a oxígeno disponible, distinguí cantidad de sangre, contenido de oxígeno y consumo. Para estudiar el riñón o el pulmón, explicá qué nueva lectura hace falta.

## Del abdomen al pulmón

La prueba de transferencia es una laparoscopia. El alumno pregunta cómo puede cambiar el monitor respiratorio durante una intervención abdominal. Quedarse mirando el pulmón mientras se narra el resto impide contestarla.

1. Ubicá el estómago respecto al diafragma y al hígado. Mostrá el problema que motiva el caso y qué función cambia con la manga. Separá el ejemplo de la decisión clínica individual.
2. Presentá al paciente, la torre, la óptica y el equipo de anestesia. En la aplicación, `bypass quirofano 25` sitúa la torre y `bypass quirofano 27` enseña el acceso. Mostrá la piel y las capas en relación con la pared. Explicá la abertura y el puerto en una recreación docente, sin convertir el ejemplo en una pauta quirúrgica para el lector.
3. Seguí con la mirada la fuente de dióxido de carbono, el insuflador, la manguera, la válvula y el espacio al que llega el gas. En `bypass quirofano 34` fijate en la línea. Una lectura de presión y una de caudal tienen unidades y significados diferentes.
4. Conservá el extremo de la óptica y la vista interna a la vez. Al cambiar la dirección de la cámara, una referencia visible en la superficie debe moverse de forma coherente en su pantalla. Señalá la diferencia entre un modelo, una endoscopia publicada y una proyección radiográfica.
5. Volvé al diafragma y seguí el otro circuito hasta el ventilador. En `bypass quirofano 52` observá de dónde procede la señal respiratoria. Explicá qué cambia en la mecánica del conjunto tórax y pulmón. Separá la presión abdominal de la medida en la vía aérea.
6. Reproducí los ensayos 63 a 66 con el mismo punto de partida. Si el máximo se parece, mirá también el tramo en que el flujo se detiene. Relacioná la curva con lo que cambió. Después recuperá la referencia y mostrá cuáles hipótesis siguen abiertas. [Estudio clínico con medidas seriadas](https://doi.org/10.1007/s11695-020-04551-y) y [estudio de mecánica respiratoria](https://pmc.ncbi.nlm.nih.gov/articles/PMC4217051/).
7. En `bypass quirofano 74` mostrá el volumen y la dirección de proyección antes de la imagen plana. El alumno debería poder encontrar el diafragma en ambas vistas y explicar por qué aparecen estructuras superpuestas.

## Control sin sonido y con sonido

- En silencio, elegí un plano amplio, un detalle y una vista oblicua. Identificá cuerpo, lado, estructura de sostén, origen y destino. Si una herramienta o un vaso aparece en el aire, revisá las mallas, la oclusión y la posición de cámara antes de agregar una flecha.
- Comprobá que el rótulo apunta a la pieza real en movimiento. Probá con etiquetas ocultas, pausa, giro, cambio de escala e inversión de la maniobra. El encuadre debe mantener el lugar de interés en una pantalla de portátil.
- Al recuperar sonido, cada término debe coincidir con la acción visible. Dejá tiempo para observar. Mantené el narrador del documental si sigue disponible. Una pausa para leer una gráfica aporta más que una transición larga.
- En cada figura publicá el nivel de evidencia. Para una sección reconstruida, declaralo. Para una imagen real, indicá la referencia, licencia y cualquier recorte. Si combinás sujetos distintos, usá correspondencias anatómicas y separá los relojes.
- Al editar un video largo integrá las ampliaciones en la etapa adecuada. Conservá la secuencia del caso y revisá la frase previa y la que sigue al corte. Ajustá la tabla de capítulos, los subtítulos y los tiempos en el material de estudio.
- Cerrá el ciclo con una prueba en el ejecutable que abre el escritorio. Verificá el destino del acceso. Abrí la consulta, llegá al detalle, alterá una variable y volvé al estado de origen. Indicá qué se pudo probar en el motor y qué quedó como propuesta.

## Trabajo limpio

Usá los recursos locales y el motor de voz disponible. Mantené un solo proyecto activo y un inventario de los archivos generados en la sesión. Usá una compilación incremental y un solo proceso pesado cuando el equipo esté justo de memoria. El alumno debe poder recuperar lo útil aunque se pierda el directorio temporal del agente.

Enviá el video directamente al codificador. Para comprobarlo, decodificá en memoria. Conservá las láminas elegidas, la verificación, el audio necesario para la app y la versión final. Si se solicita retirar temporales, contrastá la ruta, identidad, huella, propietario y uso de cada archivo. Si no está claro, conservalo. Un nombre como «work» o «cache» jamás basta para borrar una carpeta.

En Windows, si está instalada la guía `limpieza-memoria-segura-windows`, seguí su procedimiento local. Preservá accesos directos, proyectos, entregables, historial, fuentes, información de otras aplicaciones y versiones de recuperación. Medí por identidad NTFS para evitar contar enlaces físicos como copias. Documentá por separado lo que ocupa el resultado, lo que se reutiliza y lo que se retiró.
