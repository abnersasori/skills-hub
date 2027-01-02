# Reconstruir el trayecto con el atlas, una raíz y dos cámaras

## Qué puede repetir un agente

| Material disponible | Primera prueba | Qué se puede entregar |
|---|---|---|
| Solo el texto principal | Identificar la estructura, su origen, apoyo, destino y punto de vista | Una explicación y un plan de tomas. Declarar qué queda por verificar. |
| Carpeta de la skill o ZIP extraído | Ejecutar `python -I -B scripts/ensayo.py` y mirar [las capturas](atlas-visual.md) | Triangulación de reposo de 20 piezas, centros, radios y estados del injerto, dos relojes, documentación y consulta del grafo. |
| Solución de Anatomy Astra | Comparar el catálogo y las fuentes con `--proyecto`. Consultar el grafo local y abrir F4. | Contraste con los datos locales, reproducción con la interfaz instalada y, si se pide, desarrollo y captura en Unreal. |

La prueba portátil requiere Python 3.10 o posterior y biblioteca estándar. El modelo E5 solo se usa al codificar **texto nuevo** en el buscador. El material de apoyo en [assets/unreal](../assets/unreal/AstraParedVascular.h) reproduce los archivos de referencia de la aplicación 07. Están pensados para leer los algoritmos, comprobar cambios y portar el método. La cabecera de muestra se puede usar de forma independiente de esos archivos. Para renderizar toda la operación con voz, atlas completo, materiales y controles hace falta la solución de Unreal.

## 1. Empezar con la pieza que existe

1. Identificá el ejecutable vivo desde su acceso directo y comprobá la versión. Leé las instrucciones de esa raíz y verificá la última entrega. Tomá un registro recuperable antes de editar. Usá la rama Anatomy Astra. Conservá Body Design.
2. Consultá el contenido existente. Empezá por `bypass pared 2`, `bypass pared 14`, `bypass pared 18`, `bypass pared 21` y `bypass pared 22`. Conservá el tiempo y el retorno. En este proyecto, **F4** es la barra de consulta y **F** recupera las fuentes. En la ampliación de pared, **P** controla las guías sobre las figuras. En el paso de la mamaria, **V** abre la ampliación. Usá **Ver cirugía** para retomar la operación.
3. Consultá `Fuente/piezas.json` y la malla de su familia. Las claves numéricas son propias de esta edición. En la muestra portátil, la clave es el número convertido a cadena en [anatomia.json](../assets/anatomia.json). Los vértices están en centímetros. Cada terna de índices empieza en cero dentro de su pieza.
4. Identificá por separado qué procede del atlas, qué es una superficie adaptada, qué tiene procedencia clínica y qué es una construcción explicativa. Si un vaso no existe con esa identidad en la fuente, creá un ID derivado, anotá ancla, método y limitación. El ID 1368 del catálogo completo corresponde a la vena torácica interna **derecha**. No lo asignes a la vena izquierda de la vista docente.

| Relación | IDs de la solución | Control espacial |
|---|---|---|
| Manubrio, cuerpo del esternón y xifoides | 617, 506, 481 | Eje central, superior a inferior |
| Clavículas y primeras costillas | 565 y 556 izquierdas, 689 y 661 derechas | Orientación independiente de los rótulos de los vasos |
| Entrada izquierda | 1291 → 893 | Raíz fija `[4.016, 0.212, 57.200]` |
| Comparación derecha | 1329 → 884 | La raíz distinta permite detectar una inversión |
| Arco y ramas | 1258, 1257, 1260, 1293, 1321 | La aorta ascendente continúa al arco. En la disposición representada, del arco salen el tronco braquiocefálico, la carótida común izquierda y la subclavia izquierda. La subclavia derecha procede del tronco braquiocefálico. |
| Destino | 1081 | Descendente anterior en la superficie del corazón, distal a la lesión |
| Apoyo cardíaco de reposo | 1945, 1952, 1953 | Pared ventricular y paredes auriculares. La muestra no incluye todas las estructuras mediastínicas. |

Verificá el [patrón del arco y sus variantes](https://www.ncbi.nlm.nih.gov/books/NBK499911/) y el [estudio anatómico de las arterias torácicas internas](https://atm.amegroups.org/article/view/7747/html). En esa serie se observaron tanto orígenes independientes como orígenes por tronco común. Los datos de la tabla describen la escena elegida.

### Ejecutar el contraste

Desde la carpeta que contiene este SKILL.md, con un destino nuevo y fuera de la skill, ejecutá

~~~powershell
python -I -B scripts/anatomia.py --verificar --json
python -I -B scripts/anatomia.py --pulso 0.65 --libre 0 --apertura 1
python -I -B scripts/anatomia.py --pulso 0.65 --libre 1 --apertura 1
~~~

En la estación de trabajo original, si la raíz se encuentra en Documentos, podés comprobarla con

~~~powershell
$raiz = Join-Path $HOME 'Documents/Anatomy Astra'
python -I -B scripts/anatomia.py --proyecto "$raiz" --verificar
~~~

El primer control usa datos del ZIP y devuelve cero archivos externos contrastados. El segundo coteja 15 fuentes de la versión 07 con sus huellas y vuelve a extraer los tres GLB. Si la instalación cambió, registrá la diferencia y evaluá la edición nueva. No restaures archivos de otro proyecto por deducción.

La extracción lee el primer primitivo triangular y sus accesores contiguos. En estos GLB, `TEXCOORD_0.x` codifica el identificador. Convertí la posición con `(x,y,z) → 100·(x,z,y)`. Permutá los dos últimos índices de cada cara **una sola vez**. Al usar la muestra esa conversión ya se hizo. En el receptor de Unreal, comprobá normales y orden de las caras con iluminación a ambos lados. Un adaptador que ya invierta las caras puede requerir ajustar su convención. Si llega otra familia de archivos, comprobá tipo de acceso, escala, transformación de nodo, orientación y codificación de IDs antes de reutilizar el lector.

## 2. Darle apoyo físico al vaso

En [AstraApoyoDatos.inl](../assets/unreal/AstraApoyoDatos.inl), `FCampo` lee [apoyo43.bin](../assets/unreal/apoyo43.bin), los dos lados de la cara profunda de la pared. El binario contiene la cabecera ASCII `ASPAR043`, dos enteros de 16 bits para 145 × 217 muestras y un entero de 32 bits para ocho bytes por muestra. Los enteros están en orden little-endian. Leé el lado derecho y luego el izquierdo. Por lado hay 217 pares X/Y de enteros con signo de 16 bits multiplicados por 0,0005 cm. Les siguen 145 × 217 registros de ocho bytes con Y, RGB, clase, visibilidad y rigidez. La profundidad Y de la rejilla usa pasos de 0,002 cm. Cada eje nominal se lee a 12 muestras por cm. La cuadrícula empieza en Z = 36,5 cm. El campo completo pesa 505.192 bytes. La interpolación y la cobertura final están en el archivo de código.

- Seguí 893 cerca del nacimiento según las secciones originales de [AstraAccesoTorax.cpp](../assets/unreal/AstraAccesoTorax.cpp). Para 884 usá [su propia curva](../assets/unreal/AstraPiel884.inl). No reflejes el lado contrario para rellenar los datos.
- Conservá Z como coordenada de sección. En el centro del recorrido ubicá el tronco en el corredor que queda entre relieves. Interpolá con el atlas al entrar y salir del intervalo. El código enlaza ambos perfiles entre 39,20 y 39,32 y entre 53,75 y 54,22 cm. Son parámetros de la malla.
- Modelá la lámina de tejido y los vasos en el mismo marco. La cara profunda es una envolvente gráfica ajustada al relieve. Conservá el tejido de apoyo aun en la ampliación. Para los pequeños vasos compará su centro con la cubierta en varios puntos. Un centro visible visto de frente puede estar enterrado en un plano oblicuo.
- En [AstraAtlasPared.inl](../assets/unreal/AstraAtlasPared.inl), seguí `Rama`, `Ramal`, `Secundarios`, `Vaina` y `Paquete`. El tronco usa 211 intervalos longitudinales y 26 divisiones por anillo. La rama a Z = 44,24 se apoya en la superficie local y comparte un tramo antes de la bifurcación. Es una construcción inspirada en la figura 5. No es una lectura submilimétrica del GLB.
- En `Transformar` desplazá X hacia el lado del paciente en función de apertura, distancia al esternón y altura. Por encima del manubrio la deformación vascular se apaga gradualmente hasta llegar a la raíz. En los dos extremos del ciclo probá la vista frontal, la interna y otra oblicua. Alineá el separador y el contacto sobre los bordes ya deformados.
- Para la compresión del contacto, la liberación y el pulso usá fases distintas. Cuando el trayecto de trabajo se hace cargo de la mamaria izquierda, `IzquierdaExterna` evita dibujar también su tronco anterior en el mismo espacio. Retirá la sombra antigua, conservá las ramas que quedaron en la pared y mantené el vínculo hasta el punto de separación que representa el modelo.

## 3. Llevar la punta al corazón

[AstraTrayectoQ.inl](../assets/unreal/AstraTrayectoQ.inl) organiza el cambio entre pared, exposición y estado conectado. `MamariaEnPared` consulta `Arteria(1,z)`. `Nace`, `Corte` y los parámetros de transición son referencias de animación. No tienen valor de instrucciones para operar. La geometría arterial distal se calcula en [AstraInjerto.inl](../assets/unreal/AstraInjerto.inl).

1. Tomá las 75 filas de `EjeDA`. Cada una guarda estación sobre la descendente anterior, centro, vector de desplazamiento sistólico y radio. Evaluá el centro con interpolación cúbica de Hermite entre estaciones. Interpolá los desplazamientos y radios linealmente. Aplicá la fracción de pulso **una sola vez**.
2. Construí la tangente normalizando la diferencia de centros evaluados en `s ± 0.035`. En la estación 7,20, proyectá el vector `(-0.46, 0.89, 0)` sobre el plano perpendicular a esa tangente y normalizalo. La meta es el centro del vaso más esa dirección por el radio. La meta queda en la superficie. La estación 5,275 identifica la lesión y 6,27 es una referencia de encuadre.
3. Usá exactamente el final de `MamariaProximal(false)` como principio de `Encuentro(...).Trayecto(false, libre)`. Las dos curvas comparten `SalidaAlta() = (2.959, 1.941, 54.200)` y una dirección tangente. La parte alta conserva el nacimiento. La parte baja cambia por el latido y, en las últimas estaciones, por la separación de la punta.
4. Recorré ambos tramos por longitud de arco acumulada. Calculá los anillos desde la misma curva que mueve la marca y el rótulo. Transportá un marco perpendicular sin saltos en las zonas casi rectas. Al abrir la luz, compartí el contorno entre la pared del injerto y la coronaria. `Encuentro::Borde` conserva las dos superficies. Un cilindro que se limita a penetrar el otro deja dos fondos ciegos.
5. Antes del contacto mantené el interior de cada vaso separado. Tras completar la unión virtual, seguí el paso interior con un corte local y dos trayectorias visibles. La coronaria original y la placa siguen presentes. Si se representa una señal, definí su generación y sus unidades. Los puntos luminosos de la clase codifican sentido.

### Exportar una muestra para un módulo de prueba

~~~powershell
$carpeta = Join-Path $env:TEMP ("Astra-muestra-" + [Guid]::NewGuid().ToString('N'))
New-Item -Path $carpeta -ItemType Directory | Out-Null
python -I -B scripts/anatomia.py --pulso 0.5 --libre 0 --apertura 1 --exportar (Join-Path $carpeta 'MuestraAstra.inl')
~~~

Para recibir solo las curvas, elegí un nombre nuevo terminado en `.json`. Usá la salida en memoria en trabajos repetidos. El script crea archivos nuevos, nunca los sobreescribe. Conservá el resultado útil y, después de la validación, retirá cualquier temporal propio conforme al protocolo local.

**Prueba del empalme.** Las muestras se distribuyen sobre una longitud de control que cambia con el pulso. Un índice como el 39 puede desplazarse aunque el empalme no se mueva. Compará la posición explícita `empalme` con (2,959 · 1,941 · 54,200) cm. Al cotejar el archivo redondeado a seis decimales, usá una tolerancia de 0,000001 cm. Para el estado de reposo cotejá las 75 estaciones de 1081 con sus triángulos. En la estación 7,20 la distancia mínima del eje a la superficie triangular vale 0,117687 cm. El radio interpolado de 0,139232 cm describe el tubo docente y puede diferir de esa distancia en una malla simplificada. Los umbrales de regresión del lector corresponden solo a estas mallas y unidades.

La cabecera generada es C++17. Incluila en una sola unidad de prueba, seguida de [MuestraAstraUso.inl](../assets/MuestraAstraUso.inl). Funciona con dos consumidores de vértices y triángulos. Un ejemplo para un módulo de Unreal con `CoreMinimal.h` disponible es

~~~cpp
TArray<FVector> VerticesLocales;
TArray<int32> IndicesLocales;
const bool bEncontrada = MuestraAstra::EmitirPieza(1291,
    [&VerticesLocales](double X, double Y, double Z) {
        VerticesLocales.Emplace(X, Y, Z);
    },
    [&IndicesLocales](unsigned A, unsigned B, unsigned C) {
        IndicesLocales.Add(int32(A));
        IndicesLocales.Add(int32(B));
        IndicesLocales.Add(int32(C));
    });
check(bEncontrada && IndicesLocales.Num() % 3 == 0);
TArray<FVector> EjePuente;
TArray<double> Radios;
MuestraAstra::EmitirInjerto([&](unsigned I, double X, double Y, double Z, double R) {
    check(I == unsigned(EjePuente.Num()));
    EjePuente.Emplace(X, Y, Z);
    Radios.Add(R);
});
~~~

Al colocar varias piezas en un búfer, sumá la base de vértices en el consumidor de caras. No sumes la base en el lector y después otra vez al ensamblar. Asociá ID y nombre a cada sección. Recalculá normales y tangentes en la geometría visible. Para la vista original usá la pieza 893 en reposo o la trayectoria de pared adaptada. Para ver el injerto ocultá esa representación y usá la curva conectada. No les asignes el mismo cuerpo dos veces.

Las curvas `pared_izquierda`, `pared_derecha`, `injerto` y `coronaria` tienen 193 puntos cada una. Las dos últimas incluyen radio. El valor `libre=1` representa la punta en exposición y `libre=0` la punta unida. La apertura solo afecta las curvas de pared. Para animar el paso de una forma a la otra usá las fases del código nativo. El exportador no anima los triángulos de reposo del corazón ni simula todas las etapas intermedias.


## 4. Mover la cámara sin cambiar al paciente

Cada punto de interés mantiene el identificador estable, la estructura madre, una posición de reposo y una función que devuelve la posición visible al instante actual. El reloj de la clase elige la acción. El reloj de latido desplaza el punto. El estado de cámara determina cómo se proyecta. Las marcas se recalculan después de aplicar esas tres transformaciones. No almacenes una flecha como coordenada permanente de pantalla.

- [AstraClasePared.inl](../assets/unreal/AstraClasePared.inl) decide qué geometría ocupa el panel principal. `IniciarPared` conserva el estado de retorno y restablece el encuadre del capítulo. `GeometriaPared` envía `Frase` y `U` al mecanismo adecuado. La voz y las imágenes comparten el mismo segmento normalizado. En la segunda vista, `Giro` va aproximadamente de 86,3° a 88°. La persona se observa desde el interior.
- [AstraFotoPared.inl](../assets/unreal/AstraFotoPared.inl) elige entre figura publicada, vista interior y trayecto completo. La figura 1 aparece en las vistas 2, 3, 4, 14 y 18. En la 18 la arteria está en el panel grande y la imagen de comparación es una disección. La 21 incluye un recuadro interno a 90°. En la **22**, `Frase==21` activa una cámara frontal oblicua en el recuadro. La fase 22 del método de trayecto y el índice de la vista de pared son contadores distintos.
- [AstraDoblePiel.inl](../assets/unreal/AstraDoblePiel.inl) transforma el segundo modelo a la misma ventana 3D. Conservá su profundidad, sus normales y la coordenada de material en reposo. El recuadro se coloca en el plano del visor principal. No abras una segunda aplicación.

Para verificar el recuadro de la vista 22 usá centro `(2.64,4.52,48.66)`, alto `22.80 × 1.056`, giro `−72°` y elevación `10°`. En la referencia interior alta, usá centro `(1.2,7.8,48.22)`, alto `22.83`, giro `90°` y elevación `−3°`. El segundo valor es una prueba con apertura completa del recuadro de apoyo. La cámara del panel principal tiene su propio movimiento.

~~~text
g = giro en radianes
t = −elevación en radianes
frente = (cos(g)cos(t), sen(g)cos(t), sen(t))
derecha = (−sen(g), cos(g), 0)
arriba = producto vectorial de frente y derecha
q = punto − centro
denominador = alto × máximo(0,55, 1 + 0,27 × producto_escalar(q, frente) / alto)
X = producto_escalar(q, derecha) / denominador
Y = −producto_escalar(q, arriba) / denominador
~~~

Son coordenadas relativas al centro, divididas por la altura del panel. Para colocarlas en pantalla usá las dimensiones de la caja interior de `Insertar`, su margen y su recorte. Un valor negativo de X solo indica que la marca cae antes del centro de la cámara. Compará con el eje del paciente proyectado a igual Y y Z.

| Control | X del origen 893 | X del punto medio anatómico | Diferencia |
|---|---:|---:|---:|
| Recuadro frontal | −0,000908 | −0,156505 | +0,155597 |
| Referencia interior | −0,134666 | +0,057386 | −0,192052 |

Esta resta explica por qué en el recorte frontal el origen de la arteria se ve casi en el centro y sigue estando a la izquierda del paciente. En una proyección lateral donde la diferencia tiende a cero, recuperá profundidad, otra vista o un marcador anatómico registrado antes de asignar lado.

### De la imagen a la evidencia

Mantené tres clases separadas. Una lámina de otro espécimen permite comparar forma y vecindad. Un corte simulado de la malla muestra el interior construido. Una imagen adquirida de un sujeto solo se registra sobre su geometría cuando existe correspondencia verificable. En el primer caso enlazá identificadores, indicá «otra muestra» y conservá campos separados de cámara. Un ajuste visual por similitud de color no identifica el lado.

En una nueva lección de tomografía, mostrá caja anatómica, plano de corte y dirección de observación antes de pasar a los píxeles. Conservá la transformación original de posición, orientación y espaciado si existe. En una proyección radiográfica, mostrá las estructuras superpuestas a lo largo del haz. En una vista endoscópica, hacé visible desde qué punta se mira y cómo rota la cámara. Al cambiar de modalidad describí qué mide y qué detalle queda oculto. Volvé al mismo punto de interés y al mismo estado.

## 5. Conseguir un tejido húmedo que se mueva con la pieza

El material de producción en esta edición es `/Game/Astra/M_AstraPared`. La [expresión HLSL original](../assets/unreal/Astra43_tejido.usf) calcula iluminación en una expresión Custom de tres componentes conectada al color emisivo. El material es de dos caras y usa el modo Unlit porque la expresión ya evalúa la iluminación, incluidos los lóbulos GGX. Evitá iluminar por segunda vez la misma superficie. Conservá el material activo y probá cualquier nueva versión en un recurso de trabajo controlado.

| Entrada de la expresión | Nodo en Unreal | Dato |
|---|---|---|
| CoordA | TextureCoordinate 0 | X e Y de reposo |
| CoordB | TextureCoordinate 1 | Z de reposo y clase entera expresada como valor flotante |
| NormaA | TextureCoordinate 2 | X e Y de la normal que sigue la geometría |
| NormaB | TextureCoordinate 3 | Z de esa normal en el primer canal |
| Ojo | CameraVectorWS | Vector de vista normalizado en la expresión |
| TinteLocal | VertexColor | Canales lineales del tejido o de los campos que codifica la clase |
| Luz | ScalarParameter | 1,0 de partida |

1. Prepará el relieve que sí cambia el contorno, los pliegues grandes, las ramas gruesas y el apoyo. Actuá sobre rugosidad y normal para el detalle fino. Fijá las coordenadas en reposo. Desplazá los vértices y recalculá las normales de la superficie visible. La textura debe permanecer en el mismo tejido durante el pulso.
2. En `AstraParedVascular::Acabado` buscá la mezcla local de tonos del vaso y de su apoyo. En el código se encuentra en el archivo `AstraAtlasPared.inl` dentro de `AstraParedVascular`. Conservá la clase de superficie al enviarla al canal de coordenadas. 181 representa la lámina de apoyo, 182 el vaso grueso, 183 una rama, 184 la vena acompañante, 186 el hilo de ese material. Las clases son internas del sombreado. El número de la pieza anatómica es otro campo.
3. Revisá `Faro` y la rama 181 a 192. Hay una componente amplia y otra de brillo fino. En la lámina, la visibilidad modula la sombra. Un cambio de ángulo debe desplazar el brillo. La fibra y el moteado se quedan adheridos.
4. Para repetir el ensayo de color fijá el plano 7 al 93 %, resolución nativa 1920 × 1080 y el mismo encuadre. Tomá las zonas de [medidas.json](../assets/vistas/medidas.json) sobre las fuentes originales. Separá arteria y tejido vecino. Muestreá 960 píxeles por zona y ensayo con la misma semilla para ambos renders. Graficá claridad aproximada de pantalla `0.2126R + 0.7152G + 0.0722B` frente a `R − (G+B)/2`. Usá mediana, amplitud y brillo extremo para localizar artefactos y la media y desviación para repetir el control publicado. Las miniaturas JPEG son solo de lectura.
5. Conservá el [antes y el después](atlas-visual.md). En la edición 07 la diferencia media absoluta entre colores RGB medios pasó de 75,51 a 5,19 sobre 255 para la arteria y de 70,78 a 1,95 para la lámina. La dispersión del fondo sigue por debajo de la referencia. Una foto sin calibración de un preparado no identifica parámetros ópticos únicos.

## 6. Revisar una escena antes de entregarla

- **Continuidad.** Proyectá la misma rama en varias cámaras. En cinco controles de la edición 07, una discontinuidad aparente de hasta 26,83 px pasó a cero en las regiones examinadas. La continuidad de la silueta complementa la prueba sobre geometría.
- **Apoyo.** Compará el primer contacto entre los triángulos de contexto y la cubierta de la pared. En el control histórico se tomaron 48 muestras por cm, hasta 7 cm a cada lado, Z entre 41,1 y 49,6. Conservá el conjunto evaluado y revisá las intersecciones nuevas. Repetí con la pared abriéndose. Una prueba en reposo deja otras fases pendientes.
- **Cámara.** Comprobá `bypass pared 2`, `10`, `14`, `18`, `21` y `22` con el prefijo completo cada vez. Registrá para cada toma el origen, la meta y el objeto que sostiene la pieza. Si ves un salto, comprobá primero identificador, fase y transformaciones y después luz y etiquetas.
- **Regresión.** Verificá que **V**, la vuelta a cirugía, la fuente, las marcas y el reloj sigan operando en la versión instalada. Si se cambió código nativo, probá la compilación ejecutada por el acceso directo. El control de Python comprueba datos y fórmulas. No sustituye abrir la versión compilada.
- **Captura.** La solución 07 documenta la prueba de 23 vistas en `Documentacion/Operacion/Astra43_pared.md`. Reutilizá los cuadros pertinentes antes de volver a renderizar. Para una captura nueva usá su modo de prueba en un lote identificado. Para una película larga enviá los fotogramas directamente al codificador. No dejes secuencias crudas.
- **Alcance.** Verificar que una línea entra en el volumen de referencia de la subclavia no demuestra continuidad hidráulica. Los marcadores y curvas son didácticos. Antes de afirmar que una variante predice caudal hace falta definir y validar su modelo contra datos independientes.

Consultá [el contrato de datos y las pruebas de transferencia](contrato-y-pruebas.md) para agregar otra escena y mantener la navegación.