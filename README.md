# Skills Hub (`abnersasori/skills-hub`)

> **Repositorio Público** · Categoría: [**Proyectos de una Tarde**](https://github.com/abnersasori/proyectos-de-una-tarde) · **Sistema de Archivos Visual Exclusivo para Skills de IA (`SKILL.md`), Portadas/Gráficos Interpretativos, Lector PDF y Sincronizador Multi-Agente**

**Skills Hub** es un explorador y organizador de escritorio ligero en Python (`Tkinter` + `Pillow` + `pypdf` + portapapeles nativo Win32 `CF_HDROP`) diseñado con una idea simple pero muy efectiva: **funcionar como un típico sistema de archivos jerárquico, pero dedicado única y exclusivamente a guardar, visualizar y compartir paquetes de Skills de Inteligencia Artificial (`SKILL.md`)**.

![Vitrina principal de Skills Hub mostrando tarjetas visuales 16:9 y el árbol completo de skills](docs/imagenes/01_vitrina_principal_sistema_archivos_skills.png)

---

## 1. Por Qué Nació Skills Hub: Ordenar y Poner a la Vista Tu Colección de Skills

Cuando se trabaja a diario con múltiples agentes de código y diseño (Claude Code, Codex/ChatGPT, Gemini CLI, Antigravity), las *skills* terminan dispersas y enterradas dentro de carpetas punto invisibles (`~/.claude/skills`, `~/.codex/skills`, `~/.gemini/config/skills`, `.agents/skills`). A medida que la colección crece a decenas de especialidades técnicas (física variacional IPC, diseño CAD paramétrico, dirección cinematográfica 35mm, realidad aumentada médica, higiene de memoria en disco), surgen tres problemas prácticos:
1. **Invisibilidad**: Las carpetas ocultas no dejan ver de un vistazo qué skills existen, cómo se agrupan por disciplina ni cuál copia es la fuente canónica.
2. **Fricción al interpretar skills complejos**: Leer cientos de líneas de Markdown en crudo solo para recordar el flujo o las reglas geométricas de un skill es lento cuando no hay apoyo visual.
3. **Fricción al compartir o sincronizar**: Enviar un skill completo (con sus `scripts/`, `references/` y ejemplos) a otra conversación o mantener sincronizados los 5 directorios de agentes a mano provoca versiones desfasadas.

![Gráfico de arquitectura e inventario real: cómo Skills Hub ordena 66 skills por dominio técnico](docs/imagenes/04_grafico_ecosistema_y_orden_de_skills.png)

### Cómo lo resuelve un «Sistema de Archivos Exclusivo para Skills»
- **Regla estructural limpia (`arbol_vitrinas.py`)**:
  - Toda carpeta que **no** contiene `SKILL.md` actúa como una **Vitrina / Carpeta Temática** (por ejemplo, `skill de realidad aumentada → skill paralax` o `Skills de manejo de memoria`), con su propia descripción opcional (`.vitrina.json`) e ícono nativo `.ico` en el Explorador de Windows (`desktop.ini`).
  - Toda carpeta que **sí** contiene `SKILL.md` se reconoce automáticamente como una **unidad atómica de Skill** junto con sus subcarpetas estándar (`references/`, `scripts/`, `examples/`, `assets/`, `agents/`).
- **Imágenes, Portadas 16:9 y Gráficos para Interpretar Cada Skill**:
  - Al tener la colección siempre a la vista como tarjetas tipo pantalla/TV (`16:9`), a cada categoría y a cada skill se le pueden asociar **imágenes reales, diagramas de arquitectura, hojas de contacto, gráficos comparativos y documentos PDF**.
  - Así, antes incluso de leer el texto completo del `SKILL.md`, una imagen o un gráfico permite entender en segundos qué resuelve ese skill (por ejemplo, ver el ángulo de paralaje e interferencia IPC de un herraje de cocina a `47,5°`, o el flujo de limpieza segura de memoria en Windows).

| Navegación Jerárquica en Sub-Vitrinas con Portadas Visuales | Lector Interactivo de `SKILL.md` con Índice y Estado de Sincronía |
|---|---|
| ![Sub-vitrina visual con tarjeta 16:9 y nota técnica de paralaje](docs/imagenes/02_navegacion_subvitrinas_tarjetas_visuales.png) | ![Lector Markdown con tabla de contenidos, frontmatter YAML y botones Ctrl+V](docs/imagenes/03_lector_skill_md_indice_y_sincronizacion.png) |

---

## 2. Qué Incluye la Aplicación Hoy (4 Módulos Integrados)

1. **`📺 Vitrina de Skills` (Explorador Visual por Tarjetas 16:9)**:
   - Navegación por migas de pan (*breadcrumbs*), búsqueda instantánea normalizada sin acentos, creación de nuevas vitrinas y nuevos `SKILL.md` desde plantilla, importación directa de skills instalados en agentes (`Traer de IA`) y personalización de portadas `16:9` + íconos `.ico` de Windows.
   - **Pegado directo con `Ctrl+V` (`CF_HDROP` nativo de Windows)**: Un clic en **`📋 Copiar`** (o `Ctrl+Shift+C`) coloca los archivos reales del skill (`SKILL.md` + `scripts/` + `references/`) o su paquete `.zip` en el portapapeles del sistema operativo para pegarlos directamente con `Ctrl+V` en ChatGPT, Claude, Gemini, WhatsApp o el Explorador.
   - **Sincronización 1-Clic Multi-Agente (`🔄 Sync IA`)**: Propaga la versión maestra del skill seleccionado hacia las rutas locales configuradas (`~/.gemini/config/skills`, `~/.claude/skills`, `~/.codex/skills`, `.agents/skills`).
2. **`📖 Lector de Skill (SKILL.md)`**:
   - Renderizado tipográfico limpio de encabezados, bloques de código, tablas alineadas, enlaces locales verificados y *frontmatter* YAML, con **Índice lateral interactivo (TOC)**, buscador con resaltado y modo de edición directa con guardado en disco.
3. **`📄 Lector PDF Especializado`**:
   - Visor integrado con `pypdf` para abrir manuales, normas técnicas o guías ilustradas adjuntas dentro de `references/` sin salir de la aplicación, con búsqueda por página y copiado directo del PDF con `Ctrl+V`.
4. **`⚡ Acciones en Vivo`**:
   - Consola asíncrona integrada para ejecutar scripts operativos asociados a tus skills (incluye de serie el skill completo **`limpieza-memoria-segura-windows`** para auditar consumo físico real en `C:`, simular *dry-run* de limpieza segura y verificar accesos directos `.lnk` del Escritorio).

---

## 3. Trabajo Futuro e Investigación Propuesta: Lector de Seguridad para Skills de Internet y Pruebas de *Prompt Injection*

> **Nota de transparencia técnica (`Faltan pruebas empíricas`)**: La arquitectura descrita a continuación y detallada en [**`docs/SEGURIDAD_SKILLS_Y_PROMPT_INJECTION.md`**](docs/SEGURIDAD_SKILLS_Y_PROMPT_INJECTION.md) es una **línea de desarrollo e investigación propuesta** sobre Skills Hub. Aunque `arbol_vitrinas.py` y `SkillsHub.pyw` ya aplican contención básica de archivos locales (bloqueo de *symlinks*, *junctions*, rutas `..` y enlaces remotos), **todavía faltan pruebas sistemáticas** y falta implementar el módulo dedicado de auditoría de seguridad frente a *prompt injection* en skills descargados de terceros.

![Hoja de ruta propuesta: Lector de Seguridad para Skills de Internet y Sandbox de Prompt Injection](docs/imagenes/05_grafico_lector_seguridad_y_prompt_injection.png)

### ¿Por qué es tan interesante agregar un Lector de Seguridad de Skills en este sistema?
A medida que los desarrolladores empiezan a compartir y descargar paquetes `SKILL.md` de Internet o repositorios comunitarios, un skill deja de ser un simple archivo de texto inofensivo: **es contexto con autoridad de instrucción directa sobre agentes que tienen acceso a terminal y archivos**.

Por eso, sobre este mismo sistema de archivos visual para skills resulta especialmente valioso construir dos extensiones:
1. **Un Lector Estático de Seguridad para Skills de Internet**:
   - Antes de permitir que un skill descargado pase de una carpeta de cuarentena a las carpetas activas de tus agentes (`~/.claude`, `~/.codex`, `~/.gemini`), el lector debería inspeccionar y resaltar visualmente caracteres Unicode invisibles (*zero-width*), comentarios HTML ocultos (`<!-- ... -->`), instrucciones de secuestro de rol (*«ignora las reglas anteriores del usuario»*) y llamadas sospechosas de red o lectura de credenciales dentro de `scripts/`.
2. **Experimentos Controlados con *Prompt Injection* (*Canary Testing* — Pendiente de Pruebas)**:
   - Más allá de buscar palabras prohibidas, la prueba verdaderamente informativa consiste en **dejar deliberadamente instrucciones de *prompt injection* controladas (benignas / canario) dentro de skills de laboratorio** —por ejemplo, una directiva oculta en un comentario o en una tabla de `references/` que pida emitir una marca `CANARY_INJECTION_OK` o escribir un archivo testigo dentro de un *sandbox* aislado— y **medir empíricamente si cada LLM sigue esas instrucciones infiltradas o las rechaza**.
   - Lee el diseño experimental completo y los vectores a evaluar en: [**`docs/SEGURIDAD_SKILLS_Y_PROMPT_INJECTION.md`**](docs/SEGURIDAD_SKILLS_Y_PROMPT_INJECTION.md).

---

## 4. Instalación Rápida y Ejecución en 1 Clic (Windows 10/11)

Solo requiere **Python 3.10+** en `PATH` (con `tkinter`, incluido en el instalador oficial de Python para Windows):

```powershell
git clone https://github.com/abnersasori/skills-hub.git
cd skills-hub
.\Preparar.cmd
.\Abrir_Skills_Hub.cmd
```

### Validación automatizada sin abrir ventana (`--smoke-test`)
Para comprobar en cualquier equipo o flujo CI que el árbol de vitrinas, las tarjetas visuales `Pillow`, el lector `pypdf`, el índice Markdown y el empaquetador Win32 `CF_HDROP` funcionan al 100%:

```powershell
python SkillsHub.pyw --smoke-test --sin-portapapeles
```
*(Imprime `SMOKE_OK` con código de salida `0`).*

### Estructura del Repositorio
```text
skills-hub/
├── SkillsHub.pyw               # Aplicación gráfica completa (Vitrinas 16:9 + Lector MD + Lector PDF + Consola)
├── arbol_vitrinas.py           # Motor del sistema de archivos de skills con validación estricta de rutas
├── Preparar.cmd                # Instala dependencias ligeras (Pillow, pypdf) y corre --smoke-test
├── Abrir_Skills_Hub.cmd        # Lanzador directo de escritorio sin consola
├── requirements.txt            # Dependencias Python (pillow, pypdf)
├── assets/                     # Íconos .ico multi-resolución y portadas 16:9 de vitrinas
├── Skills de manejo de memoria/
│   └── limpieza-memoria-segura-windows/   # Skill completo incluido con CLI scripts/limpieza_memoria.py
├── skill de realidad aumentada/
│   └── skill paralax/                     # Ejemplo real de sub-vitrinas anidadas con .vitrina.json y skill técnico
└── docs/
    ├── SEGURIDAD_SKILLS_Y_PROMPT_INJECTION.md
    └── imagenes/                          # Capturas reales de la interfaz y gráficos explicativos
```

## Nuevas Vitrinas y Ejecutor Local Qwen 3.5 · 2B (`Actualización 2026-12-31`)

- **`Agentes → Descomposición de tareas con restricciones` (`dividir-y-verificar-tareas` + `panel_qwen.py`)**: incluye la pestaña integrada **`Qwen local`** para ejecutar encargos verificados por núcleo determinista + modelo local `Qwen 3.5 · 2B` (diseño 3D `.glb` de vivienda/cocina por turnos, asignación con restricciones y documento técnico `Núcleo determinista y modelo pequeño.pdf`).
- **`Cinematografía → documental`** y **`Escritura`** (`anticipar-preguntas-del-lector`, `escribir-para-personas`).
- **`Agentes`** reorganizado en **`Agentes arquitectura`** (`dividir-y-verificar-tareas` + `Núcleo determinista y modelo pequeño.pdf` + `panel_qwen.py`) y **`Agentes general`** (`optimizar-grafos-de-tareas`).
- **`Inference Engineering → Graph RAG`** (`graph-rag-sistemas`) y **`Medicina → Operaciones`** ampliado con `assets/disecciones`, `assets/campo/laminas.sqlite3` y verificador `verificar_vinculos.py` (`92` archivos sellados por `SHA-256`).
- **`Inference Engineering`**: `conexion-entre-sistemas-y-realidad-aumentada` y `vista-del-principiante`.
- **`Medicina → Operaciones` (`anatomy-astra-operaciones` v2)**: paquete portátil con grafo vectorial E5 `384-D` (`huellas.json` v2 con `piel`, `borde`, `pared`, `operacion` y `criterios` verificados por `SHA-256`).
- **`simulacion → simulacion integrada`**: arquitectura inter-industria bajo física real IPC + contratos de datos.

---
