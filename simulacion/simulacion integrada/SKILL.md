---
name: simulacion-integrada
description: >-
  Mega skill maestra del ecosistema Industry Simulator que sintetiza y unifica todas las
  soluciones de simulacion, fabricacion e ingenieria: nucleo-sistemas (Bus/Contratos),
  fisica real Gravedad + IPC C2 + CCD + Mates.h + DAG Grasshopper/XDSM, Automotive Design
  y Motor 4T/Elasto-IPC, Rocket Design, Furniture Design -> Fabrica de Carpinteria CNC
  (CorteTableros + G-code + naomiCAD/LiamCad/FEA CNC/Barco CNC), Diseno de Moda Kawabata
  PBD sobre personaje en tiempo real, Anatomy Astra / Body Design (Sangre.h 1D + dano por
  costillas y grupos celulares -> hospital y quirofano), Civil Super-BIM, Circuit Design
  (ngspice/AVR8js), Robotica (DroneWar, Stewart, Micro Duck), PBR/Cine 35mm e higiene de disco.
---

# Simulación Integrada — Mega Skill de `Industry Simulator`

Esta **Mega Skill** consolida en una sola especificación coherente el conocimiento operativo, las leyes físicas y las reglas de arquitectura de **todas las aplicaciones del ecosistema**, integradas dentro de **`Industry Simulator`** (`~/Documents/Industry Simulator\IndustrySimulator.exe`).

> **REGLA DE SÍNTESIS (CERO DUPLICACIÓN)**: No se clonan proyectos enteros, ni `datos/`, ni `assets/`, ni `shaders/`, ni entornos virtuales. `Industry Simulator` sintetiza el código fuente (`src\`) reutilizando las bibliotecas compiladas de `Claude Hipersimulator\hiper-simulador`, los headers fisiológicos puros de `Anatomy Astra\Source\BodyDesign` (`Sangre.h`, `Nervio.h`), el solver textil PBD Kawabata de `Diseño de Moda`, y la lógica CNC/despiece (`nucleo::cnc::Cnc` + `CorteTableros`).

---

## 1. Arquitectura Unificada (`1 Botón por Aplicación` + `Grafo Inter-Industria`)

- **Interfaz limpia**: la barra superior principal de `Industry Simulator` oculta las sub-barras saturadas heredadas y expone **exactamente 1 botón por aplicación/industria** (`14` botones en `y = 5`):
  1. `Inter-Industria` — grafo vivo de dependencias entre 10 industrias y 22 flujos causales con simulación de paros en cascada.
  2. `Carpintería CNC` — nave industrial con 4 máquinas CNC modernas (`Homag Centateq P-210`, `Biesse Selco SK-4`, `SCM Morbidelli CX-220`, `Ender-3 / Bambu H2D`) ejecutando G-code real.
  3. `Furniture` — diseño arquitectónico/mobiliario (`Colonia / Cabaña Casa 7`). Al solicitar un corte ya **no se visualiza dentro de la cocina**: redirige directo mediante el puente `[✂ Solicitar Corte CNC → Fábrica]` a la Fábrica de Carpintería.
  4. `Autos` — `Automotive Design` (chasis BIW, `Motor L4`, suspensión, resorte, calor, transmisión `5V+R` Elasto-IPC).
  5. `Cohetes` — `Rocket Design` (cámara, tobera, turbobomba, tanques LOX/RP-1, vuelo).
  6. `Moda & Textil` — Fábrica Textil → Tienda (`Plaza Fontabella`) → simulación PBD Kawabata en tiempo real sobre el personaje principal.
  7. `Anatomía/Hosp.` — fisiología hemodinámica `Sangre::FCirc`, caja torácica (24 costillas), 8 órganos vitales × 64 grupos celulares, traslado en ambulancia y Sala de Operaciones (Quirófano).
  8. `Civil` — Ingeniería Civil (`Super-BIM`, `ACI-318`, SAP/FEA, sismo).
  9. `Circuitos` — Electrónica `AMP-1700` / `ngspice 47` + lanzamiento directo a `Circuit Design.exe`.
  10. `Barco FEA` — casco CNC + hidrostática + Von Mises.
  11. `Dron` — `DroneWar` con firmware `AVR8js`.
  12. `Stewart` — plataforma de 6 GDL (`Mates.h` + `StewartControl.hex`).
  13. `Robot` — `Micro Duck` (`XgoDuckServos`).
  14. `Vicky/Cine` — ciudad y producción cinematográfica.

Ver detalle en [encapsulacion-interindustria.md](references/encapsulacion-interindustria.md).

---

## 2. Máxima Suprema de Física Real (`Cero Animaciones Falsas`)

1. **Todo emerge de la física**: gravedad ($g = 9.81\text{ m/s}^2$), inercia, barrera variacional IPC $C^2$ (Li et al. 2020), filtro continuo CCD, fricción física real (Stribeck/Coulomb/Hertz), deformación Elasto-IPC y acoplamiento `Mates.h`. Prohibidos keyframes falsos tipo Blender, `sin(t)`/`lerp` cinemáticos inventados para empujar piezas o quitar el IPC al depurar.
2. **Cero piezas flotando / cero autointersecciones (`0.000 mm`)**: todo apoyo baja hasta `y = 0.000 m`.
3. **Grafo Paramétrico DAG tipo Grasshopper / XDSM**: todo subsistema de ingeniería propaga cambios topológicamente con firmas `FNV-64`, independencia estricta del camino (`A → B → C → A`) y botón `[↺ Reset Estable]`.
4. **Hardware virtual real**: cuando un subsistema modela un microcontrolador (CNC, Dron, Stewart, Robot, ECU `14.7:1`), usa su firmware `.ino/.hex` en `AVR8js` conectado por puertos/contratos reales.

Ver detalle en [fisica-ipc-cnc-automotriz.md](references/fisica-ipc-cnc-automotriz.md).

---

## 3. Carpintería, `Furniture Design` → Fábrica CNC y `naomiCAD` / `LiamCad`

- Reglas de armado real de carpintería (R1–R9): nada flota, todo topa, todo atornillado, cada tornillo muerde, nada se encima, anclado al muro, cajones a fondo, tapa completa, nada roza al abrir.
- Flujo unificado: cuando el cliente pide un corte en `Furniture Design`, `CorteTableros` genera el despiece (`2440×1220×18 mm`, margen/kerf `10 mm`, perforaciones Ø35 mm de cazoleta) y su programa **G-code** (`G0/G1/M3/M5`), encola la orden en `FabricaCarpinteriaCNC` y **traslada la vista a la fábrica**, donde las 4 máquinas CNC ejecutan el corte con husillo y viruta física.

---

## 4. Moda, Fábrica Textil y Simulación de Ropa en Tiempo Real (`Diseño de Moda`)

- La **Fábrica Textil** produce y distribuye a la **Tienda (`Plaza Fontabella`)** prendas reales calibradas con parámetros **Kawabata** (`gramajeGsm`, `rigidezTraccion`, `rigidezFlexion`, `grosorMm`): `NUBE`, `SIERRA`, `Popelina 135`, `Ripstop 290`, `Seda Charmeuse 85`, `Bata Quirúrgica SMS`.
- Al cambiar de prenda, el solver PBD (`ModaTextilCuerpo`, basado en `TelaSimulada.h`) simula la caída y colisión sobre el torso del personaje en tiempo real.
- Cada prenda publica `atenuacionImpactoPct` en el contrato compartido con `AnatomiaCelular`, dejando lista la arquitectura para incorporar futuras protecciones balísticas (p. ej. **chaleco antibalas**).

Ver detalle en [moda-kawabata-avatar.md](references/moda-kawabata-avatar.md).

---

## 5. Anatomía Celular, Hemorragia, Ambulancia y Quirófano (`Anatomy Astra` / `Body Design`)

- Integra **directamente** los headers puros de `Anatomy Astra`: `Sangre.h` (árbol arterial 1D de 16 segmentos, elastancia doble-Hill, barorreflejo de Ursino, `FMioc` Ca²⁺/ATP) y `Nervio.h`.
- **Cadena causal de trauma**:
  $$\text{Impacto} \xrightarrow{\text{1 - atenuación}} \text{Caja Torácica (24 costillas)} \xrightarrow{\text{fractura + intrusión}} \text{Grupos Celulares (8 órganos × 64 = 512)} \xrightarrow{\text{MAP/92}} \text{Hemorragia} \to \text{Sangre::FCirc}$$
- Al caer la volemia y `Pv` en `Sangre::FCirc`, emergen naturalmente hipotensión (`MAP`), taquicardia refleja (`HR` ↑) e hipoxia/depleción de `ATP` secundaria en las células vecinas.
- El flujo completo de emergencia (`Accidente → Hemorragia Rayos-X → Ambulancia → Urgencias → Quirófano`) aplica **hemostasia quirúrgica, transfusión O-neg y fijación costal**, verificando recuperación real de `MAP` y `HR`.

Ver detalle en [anatomia-celular-hemodinamica.md](references/anatomia-celular-hemodinamica.md).

---

## 6. Visualización PBR, Cine 35mm e Higiene de Memoria/Disco

- **Calidad visual**: materiales PBR medidos (`basecoat + clearcoat` automotriz, maderas/telas con rugosidad real, lámparas escialíticas en quirófano, neblina atmosférica). En producción de video real 35mm, aplicar el flujo canónico de 3 pasos con Compuertas 1–3 y segmentación plana sin luz (`interiores-cine-35mm-sin-render`).
- **Higiene estricta de disco (`limpieza-memoria-segura-windows`)**:
  - Video siempre por *pipe* directo (`ffmpeg -i -`, `-vf vflip` para `glReadPixels`); prohibido volcar miles de `.png`/`.raw`.
  - Prohibido clonar builds completos o `venv` duplicados.
  - Compresión NTFS (`compact.exe /c`) en carpetas ASCII pesadas (`.oglab`, `.stl`, `.step`).
  - Lista sagrada intocable (historiales de chats, `outputs\`, destinos `.lnk`, portafolio CAD humano).
  - Cierre obligatorio verificando accesos directos: `verify-shortcuts --fix-icons` (`BAD_TARGET=0 | BAD_ICON=0`).

Ver detalle en [cine-pbr-higiene-disco.md](references/cine-pbr-higiene-disco.md).
