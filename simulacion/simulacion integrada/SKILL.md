---
name: simulacion-integrada
description: "Integrar simulación, fabricación e ingeniería en Industry Simulator mediante contratos de datos en nucleo::Bus. reutilizacion parametrizada de encapsulaciones existentes (DriverPasosCnc + stewart_cad::SolverMates con motores comerciales Yaskawa/Delta y guias lineales creadas Hiwin HGR25), Furniture Design (Cabana Alerce detallada + Colonia 209 casas + 137 tableros reales Cocina Estilo E - Casa 7.oglab → corte CNC → retiro a tarima → ensamblaje en fabrica o camion plataforma con 4 ruedas girando → ensamblaje en Casa 15), Diseno de Moda (Fontabella.oglab completo + Kawabata KES-FB en vivo), Automotive Design (Motor T3 + Elasto-IPC), Rocket Design, Anatomy Astra (Sangre.h 1D + 24 costillas + 512 grupos celulares → accidente NYC → ambulancia → quirofano PBR), Civil Super-BIM, Circuit Design (ngspice 47), Barco CNC FEA, DroneWar, Plataforma Stewart, Micro Duck, motor-grafico-astra (Google Earth + materiales PBR medidos + luz exterior/interior) e higiene de disco."
---

# Simulación Integrada — Mega Skill de `Industry Simulator`

Esta **Mega Skill** consolida en una sola especificación coherente la arquitectura de contratos de datos, las leyes físicas y la reutilización de encapsulaciones y activos 3D completos de **las 14 aplicaciones del ecosistema**, integradas en **`Industry Simulator`** (`~/Documents/Industry Simulator\IndustrySimulator.exe`).

> **REGLA DE ORO DE ENCAPSULACIÓN Y PARAMETRIZACIÓN (CERO EMPEZAR DE CERO / CERO MAQUETAS / CERO DUPLICACIÓN)**:
> 1. **Reutilizar encapsulaciones existentes cambiando parámetros**: nunca reinventar simuladores con animaciones falsas (`lerp`/`sin(t)`). Cuando existe un motor mecánico encapsulado (ej. `nucleo::cnc::DriverPasosCnc` + `stewart_cad::SolverMates` de `CNC Simulator`), se instancia directamente esa misma maquinaria matemática y se parametriza con nuevos componentes industriales (motores comerciales `Yaskawa Sigma-7 1.5 kW 25 mm/rev`, `Delta NEMA-34 750 W 16 mm/rev`, guías prismáticas creadas `Hiwin HGR25`, carreras `2800×2070 mm`).
> 2. **Heredar proyectos `.oglab` y `.glb` completos en su ruta original**: prohibido clonar carpetas `datos/`, `assets/` o `shaders/`, y prohibido reemplazar diseños reales por cajas primitivas. Se cargan directo los proyectos reales (`Fontabella.oglab` con sus 8 capas `.glb`, `Cocina Estilo E - Casa 7.oglab` con sus 137 tableros CAD `KC07-001..137`, `Restaurante-alerce-completo.glb` + `alerce_detalles.glb`, `colonia.json` de 209 casas y `Anatomy Astra`).
> 3. **Aislamiento de compilación (`Cero tocar Claude Hipersimulator`)**: `Industry Simulator` compila en su propio directorio (`~/Documents/Industry Simulator\build\`), generando `nucleo/mensajes.h` localmente y enlazando en modo **100% solo lectura** contra headers, `.lib` y shaders existentes.
> 4. **Motor gráfico único (`motor-grafico-astra`)**:
>    - **`MundoGeografico.h`** → globo real **Google Earth** (`astra::Tierra` + `atlas.json` EPSG:4326), distrito real **Manhattan NYC (`Chittenden Ave`)** y **Colonia / Lago Laurel**.
>    - **`MotorLuzUnificado.h`** → luz **Exterior** (`geometry_sky.frag` + `atmosphere.glsl` Rayleigh/Mie + `agx.bin`) e **Interior** (`forest-ibl.bin` + `blender.frag` + sondas radiométricas).
>    - **`BibliotecaMaterialesPBR.h` + `EscenaPBR.h`** → catálogo medido `nucleo-sistemas/datos/materiales/catalogo.json` (`conductor_nk`, `madera_marschner2005`, `clearcoat`) y composición directa con profundidad real (`dibujarSobreMundo`).
>    - **`CamaraUnificada.h`** → convención orbital única no invertida (`giro -= dx * 0.25f`, `inclina += dy * 0.25f`, zoom logarítmico + `enfocarDesdeOjo` libre de oclusión en calles e interiores).

---

<!-- contexto-verificado:inicio -->

## La orden de Casa 7 y la entrega en Casa 15

Abrí outputs/Industry_Simulator_14_Apps_e_Interacciones.contratos_bus.json y buscá ultima_orden_cnc. La orden 6 registra Casa 7, 137 piezas, plancha de 2800 × 2070 × 15 mm, modo 1 y destino 15.

En PantallaIndustria.cpp, solicitarCorteFurniture primero crea un pedido en la cola que usa 2440 × 1220 × 18. Luego publica la orden industrial con el otro formato. Conservá el formato del mensaje al repetir esa corrida.

El archivo guarda la última pieza KC07-012 y el camión con orden 1. El ensamblaje informa 137 instaladas sin identificar la orden. Para retomar, guardá el listado original de códigos y UID, la orden y el último evento confirmado por pieza en carga, llegada e instalación.

### Prueba para repetir

Interrumpí el viaje y repetí el último aviso. Compará los tres listados con el original. Cada UID debe figurar una vez por etapa. Duplicar una pieza y omitir otra también suma 137.

> Falta el historial individual de la orden 6.

_Referencias del caso_  `Industry_Simulator_14_Apps_e_Interacciones.contratos_bus.json` · `PantallaIndustria.cpp` · `FabricaCarpinteriaCNC.h` · `FabricaCarpinteriaIndustrialPBR.h` · `BusContratosIndustria.h`

<!-- contexto-verificado:fin -->

## 1. Bus Formal de Contratos de Datos (`nucleo::Bus` — `BusContratosIndustria.h`) y Barra Única (`1 Botón por App`)

- **Barra superior única**: se eliminan todas las sub-barras heredadas y se expone **exactamente 1 botón por aplicación** (`14` botones en `y = 5`), además del grafo vivo `Inter-Industria` con simulación de fallos en cascada sobre Google Earth.
- **10 sistemas registrados con `nucleo::Manifiesto` en `nucleo::Bus`** e intercambio tipado (`NLOHMANN_DEFINE_TYPE_NON_INTRUSIVE`):
  1. `furniture/orden_corte` (`MsgOrdenCorteCNC`) → `Furniture Design` publica órdenes reales de corte `.oglab` hacia `Carpintería CNC`.
  2. `cnc/pieza_cortada` (`MsgPiezaCortadaCNC`) → `Carpintería CNC` publica cada tablero cortado y retirado a tarima con el residuo real de `SolverMates` (`1.2e-11`).
  3. `cnc/despacho_camion` (`MsgDespachoCamion`) → despacha la tarima de tableros cortados hacia logística o ensamblaje en planta.
  4. `logistica/entrega_casa` (`MsgEntregaEnCasa`) → el camión plataforma reporta progreso por la avenida de la Colonia y entrega en `Casa 15`.
  5. `casa/pieza_instalada` (`MsgPiezaInstaladaCasa`) → confirma cada tablero ensamblado de abajo arriba (`y = 0` hacia arriba) en fábrica o dentro de `Casa 15`.
  6. `moda/prenda_equipada` (`MsgPrendaEquipada`) → `Fontabella 202` publica parámetros Kawabata KES-FB (`gramaje`, `tracción`, `flexión`, `atenuaciónImpactoPct`) hacia `Anatomía`.
  7. `autos/impacto_vehicular` (`MsgImpactoVehicular`) → cinemática vehicular y energía de impacto en `Chittenden Ave NYC`.
  8. `anatomia/estado_hemodinamico` (`MsgEstadoHemodinamico`) → `Sangre::FCirc` publica `MAP`, `HR`, `volemia`, `sangradoMlS`, costillas fracturadas y grupos celulares lacerados.
  9. `hospital/quirofano` (`MsgIntervencionQuirofano`) → sala de operaciones PBR aplica hemostasia quirúrgica, transfusión `O-neg` (`180 mL/s`) y fijación costal.
  10. `industria/energia_red` (`MsgRedElectrica`) + `sistemas/telemetria` (`MsgTelemetriaSistemas`) → acoplamiento eléctrico (`Circuitos ngspice 47`) y estado de las 14 apps.

Ver detalle en [encapsulacion-interindustria.md](references/encapsulacion-interindustria.md).

---

## 2. Carpintería CNC Parametrizada (`DriverPasosCnc` + `SolverMates`), Retiro, Camión y Ensamblaje

1. **Parametrización de la encapsulación real (`FabricaCarpinteriaIndustrialPBR.h`)**:
   - Reutiliza `nucleo::cnc::DriverPasosCnc` (pulsos reales `EventoPin` `STEP/DIR`) acoplado a un ensamble multicuerpo de **7 cuerpos rígidos** resuelto en cada paso por `stewart_cad::SolverMates::resolver` (`6` mates `Concentrico` de guías lineales creadas + `3` transmisiones `Cremallera` + `3` motores comerciales `montado`, residuo `1.2e-11`, `0%` `lerp` cinemático falso).
   - Permite conmutar en caliente **motores comerciales** (`Yaskawa Sigma-7 1.5 kW AC Servo 25 mm/rev`, `Delta ECMA NEMA-34 750 W 16 mm/rev`, `Stepper 5 mm/rev`) y **guías lineales creadas** (`Hiwin HGR25 + Husillo`, `Doble Patín + Cremallera Helicoidal`), además de alternar a 1 clic con la **referencia base `Ender-3 AVR8js`** en Casa 7.
2. **Despiece real `.oglab` y cadena logística completa**:
   - Carga los **137 tableros CAD reales (`KC07-001..137`)** desde `Cocina Estilo E - Casa 7.oglab` (`.cache`), anidados en planchas de `2800 × 2070 × 15 mm`.
   - Al terminar el contorno de cada pieza, **el tablero se retira físicamente de la mesa de vacío hacia la tarima** (dejando el hueco fresado visible en la plancha).
   - Soporta **ambas rutas operativas**:
     - **Ensamblaje directo en Fábrica**: armado físico de abajo arriba (`y = 0.000 m` hacia arriba, `0` piezas flotando) junto al router CNC.
     - **Despacho en Camión Plataforma → Ensamblaje en Casa 15**: el camión plataforma (con sus 4 ruedas PBR girando a $\omega = v / R$, $R = 0.3313\text{ m}$) recorre la calle principal de la Colonia (`z_furn ∈ [-5.5, +5.5]`) con la tarima cargada hasta **Casa 15** (`[49, 0.15, -20.5]`), donde las 137 piezas se ensamblan en orden constructivo real dentro del espacio vacío de cocina.
3. **Preservación de anclas de `ColoniaDestino.h`**:
   - `ColoniaDestino.h` exige que `cine::colonia` conserve exactamente `461` instancias (`crudo.size() == L.size()`) para detectar `Casa 7` y activar `Stewart`, `Micro Duck` y `Ender-3`. Los detalles extra (`alerce_detalles.glb` de la Cabaña Alerce) se anexan después mediante `cine::anexarDetallesCabana(...)` antes de `colonia->restaurar(...)`.

Ver detalle en [fisica-ipc-cnc-automotriz.md](references/fisica-ipc-cnc-automotriz.md).

---

## 3. Moda & Textil (`Fontabella.oglab` Completo + Kawabata KES-FB)

- Carga la tienda **`Fontabella 202` completa** desde `Fontabella.oglab` (`Vitrina.glb`, `Mobiliario.glb`, `Coleccion.glb`, `Rotulo.glb`, `Bonneville.glb`, `Tarima.glb`, `Cumbre.glb` y `Abner.glb` con el pedestal `A0 · Base` filtrado para apoyar los pies en `y = 0.000 m`).
- Al seleccionar prendas (`NUBE`, `SIERRA`, `Popelina 135`, `Ripstop 290`, `Seda Charmeuse 85`, `Bata Quirúrgica SMS`), el solver Kawabata PBD actualiza la prenda equipada en tiempo real y publica `MsgPrendaEquipada` en `nucleo::Bus`.

Ver detalle en [moda-kawabata-avatar.md](references/moda-kawabata-avatar.md).

---

## 4. Anatomía Celular, Hemorragia, Ambulancia y Quirófano PBR (`Anatomy Astra`)

- Acopla directamente `Sangre.h` (`Sangre::FCirc` 1D de 16 segmentos arteriales, elastancia doble-Hill, barorreflejo de Ursino, Ca²⁺/ATP) y `Nervio.h` con las mallas reales de `Anatomy Astra` (`hueso.glb`, `viscera.glb`, `arteria.glb`, `vena.glb`, `nervio.glb`).
- **Cadena causal verificada**: impacto vehicular en `Chittenden Ave NYC` (atenuado por la prenda equipada en `nucleo::Bus`) → caída balística bajo gravedad ($g = 9.81\text{ m/s}^2$) → fractura costal (`24` costillas) → laceración de `512` grupos celulares (`8` órganos × `64`) → caída de volemia y `MAP`, taquicardia refleja `HR` → traslado en ambulancia PBR → **Sala de Operaciones PBR** (`hemostasia + transfusión O-neg 180 mL/s + fijación costal`) con estabilización hemodinámica comprobable.

Ver detalle en [anatomia-celular-hemodinamica.md](references/anatomia-celular-hemodinamica.md).

---

## 5. Las 14 Aplicaciones Encapsuladas y Regla de Higiene de Disco (`limpieza-memoria-segura-windows`)

- **Cobertura completa en barra única**: `Inter-Industria` (Google Earth), `Carpintería CNC` (`SolverMates 2800×2070` + `Ender-3 AVR8js`), `Furniture` (Cabaña Alerce + Colonia 209 + Casa 7), `Autos` (`Automotive Design` Camry Clase-A + Motor T3 + Elasto-IPC), `Cohetes` (`Rocket Design` Starbase + 9 motores metano), `Moda & Textil` (`Fontabella 202`), `Anatomía/Hosp.` (`Anatomy Astra` + Quirófano), `Civil` (`Super-BIM` Manhattan), `Circuitos` (`ngspice 47 / AMP-1700`), `Barco FEA` (`217.4 t` + Von Mises 10 Hz en Lago Laurel con cámara desde aguas abiertas `centroAgua`), `Dron` (`DroneWar AVR8js`), `Stewart` (`SPUdeS V2 6-DOF` 50/50 teleoperación), `Robot` (`Micro Duck / XGO-Duck` Featherstone + ONNX) y `Vicky/Cine` (producción cinematográfica NYC).
- **Higiene estricta de disco**:
  - Grabación de video exclusivamente por *pipe* directo (`ffmpeg -i - -vf vflip`); cero miles de `.png`/`.raw` temporales en disco.
  - Purga obligatoria de binarios intermedios en `scratch\` al terminar la verificación.
  - Verificación final obligatoria de accesos directos del Escritorio con `verify-shortcuts --fix-icons` (`BAD_TARGET=0 | BAD_ICON=0`).

Ver detalle en [cine-pbr-higiene-disco.md](references/cine-pbr-higiene-disco.md).
