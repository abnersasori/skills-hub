---
name: limpieza-memoria-segura-windows
description: >-
  Audita quién consumió espacio en disco C: (bytes físicos reales con GetCompressedFileSizeW),
  establece el protocolo preventivo de higiene de disco para que los agentes IA no llenen el
  almacenamiento y ejecuta limpieza segura sin borrar chats, contexto técnico, entregables
  outputs\, proyectos CAD humanos ni accesos directos del Escritorio. Incluye limpieza
  quirúrgica de binarios temporales en work/ y scratch/, cachés UE5 y builds viejos, papelera
  y cachés de paquetes, deduplicación exacta SHA-256 por hardlinks NTFS (separando local vs.
  OneDrive), compresión transparente compact.exe y verificación obligatoria de todos los .lnk
  e íconos del Escritorio.
---

# Limpieza Segura y Manejo de Memoria en Windows (`C:`)

<!-- contexto-verificado:inicio -->

## Qué verificar antes de confiar en las copias y los accesos

Probá las guardas sin tocar tus archivos con `python scripts/pruebas_guardas.py`. El ensayo usa un sistema de archivos simulado. Si falla o falta la prueba, detené cualquier operación que vaya a sustituir archivos.

Dos videos con los mismos bytes, uno bajo `work` y otro en `outputs`, deben producir cero parejas. En una simulación de `dedup` revisá `candidate_pairs`. Tanto el original como el posible duplicado tienen que ser elegibles. Un candado añadido después de enumerar debe impedir la sustitución. `full-safe` comparte el control de deduplicación.

Para un acceso directo de Python, revisá `verify-shortcuts`, la ruta del intérprete, el script de inicio y el icono. Si el argumento apunta directamente a un `.pyw` o `.py`, comprobá `python_script_exists` y cotejá la ruta con la aplicación que debía abrirse.

### Prueba para repetir

La prueba negativa conserva el intérprete y simula que falta el script. Tiene que detectarlo. También debe incluir una pareja de control con dos archivos libres y ninguna con un extremo protegido.

> Que un archivo exista sólo verifica la ruta. Un acceso con lanzador intermedio requiere comprobar por separado qué programa termina ejecutando.

_Referencias del caso_  [limpieza_memoria.py](<scripts/limpieza_memoria.py>) · [pruebas_guardas.py](<scripts/pruebas_guardas.py>)

<!-- contexto-verificado:fin -->

## Resumen / Cuándo Usar Este Skill
Usar este skill **siempre** antes, durante y después de tareas pesadas de agentes IA, o cuando el usuario pida:
- **Auditar** qué app o agente de IA llenó el disco (`"¿quién ocupó tanto espacio hoy?"`, `"¿por qué bajó de 328 a 292 GB?"`).
- **Trabajar limpio** en Codex, Claude Code o Gemini/Antigravity sin dejar decenas o cientos de GB de basura temporal.
- **Limpiar** basura temporal para recuperar GB o volver a una meta (`"limpia la memoria sin romper nada"`, `"necesito 300+ GB libres"`).
- **Optimizar** espacio sin borrar nada mediante deduplicación exacta `SHA-256` o compresión transparente NTFS (`compact.exe`).

Todos los comandos mutadores del script [limpieza_memoria.py](./scripts/limpieza_memoria.py) funcionan en **modo `dry-run` por defecto** y solo borran o modifican cuando se agrega `--apply`.

---

## Protocolo Preventivo de Higiene de Disco para Agentes IA (Cómo Trabajar sin Llenar el Disco)

> **REGLA OBLIGATORIA PARA CODEX, CLAUDE CODE Y GEMINI/ANTIGRAVITY:**
> Los agentes no deben esperar a que el usuario se quede sin espacio. Cada agente es responsable de no generar basura masiva y de limpiar sus propios intermedios conforme avanza.

### 1. *Pipe* Directo, Cero Volcado Masivo en Disco
- Al renderizar video o mezclar audio, usar *pipes* (`ffmpeg -i -`) o salida comprimida directa (`.mp4` / `.m4a`).
- **Prohibido** dejar miles de fotogramas `.png`/`.ppm` o gigabytes de `.pcm`/`.raw`/`.npy` acumulados en `work\` o `scratch\`.
- Si un paso técnico exige archivos intermedios, **borrar ese lote apenas quede verificado el entregable final en `outputs\`**, conservando siempre los scripts, JSON, CSV, subtítulos y notas (`<= 5 MB`) para mantener el contexto intacto.

### 2. Cero Clones de Builds y Entornos `venv` Duplicados
- **Prohibido** copiar proyectos Unreal enteros dentro de `work\` (`A2\`, `Salida*` repetidos, cachés `.pak`/`.pch` de `30–60 GB`) o crear entornos virtuales Python `venv` de `5–8 GB` por cada chat.
- Reutilizar los entornos existentes (`C:\Python313`, `uv`) y purgar carpetas de *staging* apenas termine el empaquetado final.

### 3. Compresión NTFS Inmediata en Archivos ASCII Pesados
- Toda carpeta que genere escenas ASCII `.oglab` (`~91%` de ahorro físico), mallas crudas `.stl`/`.step`/`.f32` o respaldos `.blend1`/`.3dmbak` debe mantenerse bajo compresión transparente de Windows (`compact.exe /c /s:<dir> /i /q`).

### 4. Cero Copias Redundantes de Activos `>= 2 MB`
- No duplicar `.glb`, `.bc7`, `.onnx`, `.mp4` ni `.pak` entre carpetas de trabajo: referenciar la ruta existente o unificar duplicados exactos mediante *hardlinks* NTFS **dentro del mismo dominio** (nunca cruzar la frontera de `OneDrive`).

### 5. Auto-Limpieza Obligatoria al Cerrar Cada Tarea Pesada
- Antes de responder `"listo"` o `"terminado"` en una tarea de video, Unreal, simulación o entrenamiento:
  1. Mover todo resultado que NO deba borrarse a `outputs\` o `NO_BORRAR\` (o crear un archivo candado `.NO_BORRAR` en esa carpeta).
  2. Medir el peso físico real de su propia carpeta `work\` o `scratch\`.
  3. Eliminar sus binarios temporales intermedios ya consumidos (sin tocar `outputs\`, `NO_BORRAR\`, imágenes curadas `< 40`, historial del chat ni archivos de código/contexto `<= 5 MB`).
  4. Verificar con `verify-shortcuts` que todos los accesos directos e íconos del Escritorio sigan intactos (`BAD_TARGET=0 | BAD_ICON=0`).

---

## Protocolo de Carpetas Intocables (`NO_BORRAR\` y Archivo Candado `.NO_BORRAR`)

> **CÓMO LE DICE UN AGENTE (CODEX, CLAUDE O GEMINI) A LA LIMPIEZA QUE ALGO NO SE TOCA:**
> Este sistema está implementado directamente en [limpieza_memoria.py](./scripts/limpieza_memoria.py). Si el usuario pide guardar un resultado o una carpeta con imágenes/renders aprobados, el agente **DEBE** blindarlo con cualquiera de estas dos señales (o ambas):

### Opción 1 — Carpetas Sagradas por Nombre (100% Intocables)
Cualquier carpeta llamada (sin importar mayúsculas/minúsculas ni nivel de profundidad, incluso dentro de `work\` o `scratch\`):
- `outputs\`
- `NO_BORRAR\`
- `FINAL\`
- `ENTREGABLES\`
- `IMAGENES_CLAVE\`

Todo archivo y subcarpeta dentro de ellas queda **bloqueado automáticamente** contra borrado.

### Opción 2 — Archivo Candado `.NO_BORRAR` (o `NO_BORRAR.txt`)
Para blindar **cualquier carpeta ya existente sin moverla**, el agente crea un archivo llamado **`.NO_BORRAR`** (o **`NO_BORRAR.txt`**) dentro de esa carpeta con una línea describiendo qué protege:
```text
Resultado aprobado: imágenes finales generadas en ChatGPT — NO BORRAR
```
En cuanto `limpieza_memoria.py` detecta `.NO_BORRAR` o `NO_BORRAR.txt` en esa carpeta o en cualquier ancestro, **omite toda esa rama por completo** durante `clean-ai` y `clean-unreal`.

### Opción 3 — Protección Automática de Imágenes Curadas (`< 40` archivos) y Modelos 3D
- Dentro de `work\` y `scratch\`, **cualquier carpeta que contenga menos de `40` imágenes** (`.png`, `.jpg`, `.jpeg`, `.webp`) se trata automáticamente como imágenes de referencia o resultados de ChatGPT y **se conserva intacta**.
- **Protección dura de modelos 3D (`0%` pérdida de autos/piezas):** `limpieza_memoria.py` **NUNCA** borra archivos `.glb`, `.gltf`, `.fbx`, `.blend`, `.3dm`, `.gh`, `.ghx`, `.sldprt`, `.sldasm`, `.f3d`, `.step`, `.stp` ni `.stl` dentro de `work\` o `scratch\`, sin importar su tamaño.
- Solo se limpian automáticamente secuencias masivas de fotogramas de render (`>= 40` imágenes en la misma carpeta) y binarios temporales (`.pak`, `.pch`, `.pcm`, `.raw`, `.npy`, `.ppm`).

---

## Protocolo de Versión Final Autocontenida (`FINAL\` + `MANIFEST_VIVO.json`)

> **POR QUÉ A VECES DESAPARECÍAN AUTOS O MODELOS EN LIMPIEZAS PASADAS:**
> Cuando un agente compila un `.exe` que sigue leyendo `.glb`, texturas o `datos\` desde carpetas temporales (`work\`, `taller-*`, `scratch\`), o deja 10 copias sueltas sin decir cuál es la versión viva, es imposible limpiar con `100%` de certeza sin arriesgar un activo real.

### Regla Obligatoria al Entregar una Versión Funcional Nueva
1. **Todo autocontenido junto al `.exe` final:** al lograr una versión que funciona (C++, Unreal, Python o Three.js), el ejecutable y **todos los activos que lee en tiempo de ejecución** (`.glb` de autos/muebles/órganos, texturas `.bc7`, `datos\`, `recursos\`, `.dll`, `.ico`) deben quedar **dentro de la misma carpeta final** (`FINAL\` o la carpeta destino del `.lnk`), **jamás** leyendo rutas sueltas de `work\`, `taller-*` o `%TEMP%`.
2. **Crear `MANIFEST_VIVO.json` + `.NO_BORRAR` en esa carpeta final:**
   ```json
   {
     "app": "Nombre de la App",
     "ejecutable": "build/Release/App.exe",
     "carpetas_activos": ["datos", "recursos", "modelos"],
     "version_anterior_reemplazada": "ruta/de/build_viejo_si_existe"
   }
   ```
   Al detectar `MANIFEST_VIVO.json`, `limpieza_memoria.py` **bloquea automáticamente** toda esa carpeta y sus subcarpetas contra borrado.
3. **Acceso directo `.lnk` apuntando solo a la versión final:** nunca apuntar un `.lnk` del Escritorio hacia `work\`, `scratch\` o `taller-*`.
4. **Cero sorpresas (Notificar si hay desorden):** si un agente dejó carpetas ambiguas grandes (`taller-*`, duplicados sin `MANIFEST_VIVO.json`, `outputs\` masivos), **no se borran a ciegas**: se limpian solo cachés/compilaciones 100% seguras y se notifica al usuario para decidir juntos.

---

## Receta Completa Paso a Paso (Las 6 Fases de Cada Limpieza)

Este es el procedimiento exacto que se ejecuta en cada limpieza completa de `C:` para recuperar cientos de GB sin romper ninguna app, chat ni archivo humano:

### Fase 1 — Auditoría Física Real y Mapa de Procesos Vivos
- Medir `C:` libre/usado/total, `pagefile.sys` e `hiberfil.sys` con `GetCompressedFileSizeW` (bytes físicos reales en disco, no tamaño lógico).
- Ejecutar `audit --hours 24` para detectar exactamente qué chats o carpetas crecieron y cuáles siguen siendo usados por un proceso activo.
- Leer dinámicamente todos los `.lnk` de `~/Desktop\*.lnk` para blindar sus destinos y directorios de trabajo.

### Fase 2 — Blindaje de la Lista Sagrada
- Verificar antes de cualquier borrado que queden **100% excluidos**: historiales de chat, código/contexto `<= 5 MB` dentro de `work\`/`scratch\`, carpetas `outputs\`, `.codex\.chatgpt-projects`, destinos `.lnk` activos, portafolio humano en `OneDrive\Documents\proyectos`, caché de `Fusion 360`, suites CAD/FEA y `C:\pagefile.sys`.

### Fase 3 — Limpieza Quirúrgica de Temporales IA, Unreal y Cachés
- **Agentes IA (`clean-ai`):** en chats **inactivos** de Codex (`Documents\Codex\*\*\work|tmp|browser_sandbox` y archivos sueltos `.raw`/`.pcm >= 50 MB` en raíz) y Gemini (`brain\*\scratch|browser_sandbox` `> 3 h`, excluyendo el chat actual), borrar **únicamente binarios pesados temporales** y conservar intactos todos los scripts/texto/JSON/MD `<= 5 MB`.
- **Unreal Engine (`clean-unreal`):** limpiar `Intermediate\`, `DerivedDataCache\`, subcarpetas regenerables de `Saved\` (`ShaderDebugInfo`, `Cooked`, `StagedBuilds`, `Shaders`, `Logs`, `Crashes`, `Temp`, `Autosaves`) y builds `Salida*` antiguos (`> 12 h`) que **no** sean el más reciente ni estén apuntados por ningún `.lnk`.
- **Sistema y Papelera (`clean-caches --include-recycle-bin`):** vaciar `C:\$Recycle.Bin`, `uv\cache`, `pip\cache`, `npm-cache\_cacache`, `CrashDumps`, `ProgramData\NVIDIA Corporation\Downloader` y temporales `> 3 h` en `AppData\Local\Temp`.

### Fase 4 — Deduplicación Exacta `SHA-256` por *Hardlinks* NTFS
- Ejecutar `dedup --domain both` en **3 etapas de verificación exacta**: `(ext, st_size)` → `MD5 parcial (64 KB + 64 KB)` → `SHA-256 completo`.
- Reemplazar copias idénticas (`>= 2 MB` de `.glb`, `.bc7`, `.mp4`, `.mov`, `.zip`, `.pak`, `.ucas`, `.utoc`, `.onnx`, `.onnx_data`, `.pdf`, `.tif`, `.lut`, `.a`, `.dll`, `.pyd`) con *hardlinks* NTFS usando respaldo/rollback atómico `.dedup_tmp`, **separando estrictamente el dominio local del dominio `OneDrive`**.

### Fase 5 — Compresión Transparente NTFS (`compact.exe`)
- Sin borrar ni mover un solo archivo, comprimir con `compact.exe /c /s:<dir> /i /q` escenas ASCII `.oglab` (`~91%` ahorro), mallas crudas `.stl`/`.step`/`.blend`, `Anatomy Astra`, `.chatgpt-projects` (`CAM claude`, `LiamCad`), `runtime`, `AppData\Local\Programs`, `Proyecto claude ingenieria civil` y suites CAD pesadas. Desde afuera todo se ve y abre igual.

### Fase 6 — Verificación y Reparación Obligatoria del Escritorio
- Ejecutar `verify-shortcuts --fix-icons`: comprobar el `100%` de accesos directos `.lnk` del Escritorio. Si un `.ico` externo desapareció pero el `.exe` destino existe, reapuntar `IconLocation` a `<TargetPath>,0` y refrescar con `ie4uinit.exe -show`.
- Criterio de cierre obligatorio: **`BAD_TARGET=0 | BAD_ICON=0`**.

---

## Lista Sagrada Intocable (PROHIBIDO Borrar Jamás)

| Categoría | Rutas / Extensiones Protegidas |
| :--- | :--- |
| **Historial y contexto de chats** | `.claude\projects`, `.codex\sessions`, `thread_history_1.sqlite`, `state_5.sqlite`, `memories_1.sqlite`, `.codex\generated_images`, `.gemini\antigravity\conversations`, `transcript*.jsonl`, `.user_uploaded\`, artefactos `.md` en raíz |
| **Contexto técnico en `work/` y `scratch/`** | Todos los archivos `<= 5 MB` con extensión `.py`, `.pyw`, `.ps1`, `.cmd`, `.bat`, `.sh`, `.cpp`, `.c`, `.cc`, `.cxx`, `.h`, `.hpp`, `.inl`, `.cs`, `.hlsl`, `.ush`, `.usf`, `.glsl`, `.vert`, `.frag`, `.uproject`, `.uplugin`, `.ini`, `.md`, `.txt`, `.json`, `.jsonl`, `.yaml`, `.yml`, `.toml`, `.xml`, `.csv`, `.tsv`, `.srt`, `.vtt`, `.ass`, `.html`, `.htm`, `.css`, `.js`, `.mjs`, `.ts`, `.tsx`, `.sql`, `.tex`, `.bib` |
| **Entregables y carpetas candado** | Cualquier carpeta llamada `outputs\`, `NO_BORRAR\`, `FINAL\`, `ENTREGABLES\`, `IMAGENES_CLAVE\`, cualquier carpeta con archivo `.NO_BORRAR` / `NO_BORRAR.txt` / `MANIFEST_VIVO.json`, `pelicula jason` y `.codex\.chatgpt-projects` (`CAM claude`, `LiamCad`, `NURBSI`, etc.) |
| **Modelos 3D y CAD (incluso en `work\`)** | Todos los `.glb`, `.gltf`, `.fbx`, `.blend`, `.3dm`, `.gh`, `.ghx`, `.sldprt`, `.sldasm`, `.f3d`, `.step`, `.stp`, `.stl` (sin límite de tamaño) |
| **Imágenes curadas dentro de `work\`/`scratch\`** | Cualquier subcarpeta con `< 40` archivos `.png`/`.jpg`/`.jpeg`/`.webp` (solo se depuran volcados masivos `>= 40` fotogramas o `.ppm`) |
| **Aplicaciones activas del Escritorio** | Cualquier carpeta/archivo ancestro o descendiente de `TargetPath` o `WorkingDirectory` de los `.lnk` en `~/Desktop\*.lnk` (resuelto dinámicamente en tiempo de ejecución) |
| **Portafolio humano y CAD** | `~/Documents\proyectos`, caché de `Autodesk Fusion 360`, suites `ANSYS Inc`, `SOLIDWORKS`, `Rhino 8 / Grasshopper`, `Mastercam 2027`, `KiCad 10.0`, `Blender` y cualquier `.sldprt`/`.sldasm`/`.3dm`/`.gh`/`.ghx`/`.f3d` |
| **Sistema** | `C:\pagefile.sys` (memoria virtual de Windows) |
| **Descargas** | `Downloads` solo se audita; **nunca** se borran archivos de `Downloads` salvo instrucción explícita del usuario |

---

## Flujo Operativo / Inicio Rápido (`uv run`)

### 1. Modo Auditoría (Solo lectura — primero siempre)
```powershell
uv run "<ruta_skill>\scripts\limpieza_memoria.py" audit --hours 24 --output "<out>\audit.json"
```

### 2. Modo Limpieza Segura (Primero `dry-run`, luego `--apply`)
```powershell
# Simulación sin borrar nada (dry-run)
uv run "<ruta_skill>\scripts\limpieza_memoria.py" full-safe --min-age-min 30 --exclude-brain <ID_CHAT_ACTUAL> --include-recycle-bin --output "<out>\dryrun.json"

# Ejecución real cuando el usuario lo apruebe
uv run "<ruta_skill>\scripts\limpieza_memoria.py" full-safe --min-age-min 30 --exclude-brain <ID_CHAT_ACTUAL> --include-recycle-bin --apply --output "<out>\apply.json"
```

### 3. Limpieza de Proyectos Unreal (`Anatomy Astra`, etc.)
```powershell
uv run "<ruta_skill>\scripts\limpieza_memoria.py" clean-unreal --project "@BODY_DESIGN_ASTRA_ROOT@" --output "<out>\ue_dry.json"
uv run "<ruta_skill>\scripts\limpieza_memoria.py" clean-unreal --project "@BODY_DESIGN_ASTRA_ROOT@" --apply --output "<out>\ue_apply.json"
```

### 4. Compresión Transparente NTFS (sin borrar ni mover nada)
```powershell
uv run "<ruta_skill>\scripts\limpieza_memoria.py" compress --targets "@BODY_DESIGN_ASTRA_ROOT@" "~/.codex\.chatgpt-projects\g-p-6ac716e533c4819191bda346baac0143\CAM claude" --apply --output "<out>\compact.json"
```

### 5. Verificación Obligatoria del Escritorio (Siempre al final)
```powershell
uv run "<ruta_skill>\scripts\limpieza_memoria.py" verify-shortcuts --fix-icons --output "<out>\shortcuts.json"
```

---

## Subcomandos de `scripts/limpieza_memoria.py`

| Subcomando | Flags principales | Acción |
| :--- | :--- | :--- |
| `audit` | `--hours <float> --output <json>` | Mide espacio libre en `C:` y lista carpetas con crecimiento reciente en bytes físicos reales + `work/`/`scratch/` reclamables. |
| `clean-ai` | `--min-age-min <int> [--exclude-brain <id>] [--apply] --output <json>` | Borra solo binarios pesados intermedios dentro de `Documents\Codex\*\*\work|tmp|browser_sandbox`, archivos sueltos `.raw`/`.pcm >= 50 MB` en raíz de chats inactivos y `brain\*\scratch|browser_sandbox` (`>= 180 min`), preservando contexto `<= 5 MB` y `outputs\`. |
| `clean-unreal` | `--project <ruta> [--apply] --output <json>` | Borra `Intermediate`, `DerivedDataCache`, subcarpetas regenerables de `Saved\` y builds `Salida*` antiguos (`> 12 h`) no apuntados por ningún `.lnk`. |
| `clean-caches` | `[--include-recycle-bin] [--apply] --output <json>` | Limpia `uv\cache`, `pip\cache`, `npm-cache\_cacache`, `CrashDumps`, `NVIDIA\Downloader`, archivos `> 3 h` en `AppData\Local\Temp` y opcionalmente `C:\$Recycle.Bin`. |
| `dedup` | `--domain <local|onedrive|both> [--min-mb <int>] [--apply] --output <json>` | Deduplicación de 3 etapas (`(ext, size)` → MD5 parcial 64 KB+64 KB → SHA-256 completo) usando *hardlinks* NTFS con respaldo/rollback `.dedup_tmp`, separando estrictamente rutas locales de `OneDrive`. |
| `compress` | `--targets <rutas...> [--apply] --output <json>` | Ejecuta `compact.exe /c /s:<dir> /i /q` reportando GB sin comprimir y GB ganados por carpeta. |
| `verify-shortcuts` | `[--fix-icons] --output <json>` | Valida todos los `.lnk` de `~/Desktop\*.lnk`; con `--fix-icons` reapunta íconos rotos al `.exe` destino y refresca la caché (`ie4uinit.exe -show`). |
| `full-safe` | `--min-age-min <int> [--exclude-brain <id>] [--include-recycle-bin] [--apply] --output <json>` | Orquesta `audit` → `clean-ai` → `clean-caches` → `dedup --domain both` → `verify-shortcuts` en un solo reporte JSON unificado. |

---

## Errores Comunes y Reglas Aprendidas
1. **Usar `GetCompressedFileSizeW` y no `st_size`:** en archivos comprimidos con NTFS o WoF (`/exe:xpress8k`), `st_size` infla el uso real y engaña el diagnóstico.
2. **Omitir `FILE_ATTRIBUTE_REPARSE_POINT` (`0x400`) solo en directorios:** Windows WoF marca **archivos** comprimidos con `0x400`; si lo saltas en archivos te pierdes decenas de GB en la auditoría.
3. **Prefijo `\\?\` en rutas largas:** carpetas como `.claude\projects\...` superan 260 caracteres; sin `\\?\` Windows lanza `WinError 3`.
4. **Nunca cruzar la frontera de `OneDrive` con *hardlinks*:** el dominio `local` y el dominio `onedrive` se deduplican siempre por separado y se ignoran archivos *cloud-only* (`0x400000 | 0x1000`).
5. **Nunca limpiar un `work\` de Codex activo:** verificar procesos en ejecución y antigüedad mínima antes de borrar.
6. **PowerShell 5.1:** encadenar con `;` (nunca `&&`) y pasar siempre los scripts largos a archivo `.py` o `@' ... '@ | python -`.
7. **Excluir siempre la conversación actual:** al limpiar `brain\*\scratch`, pasar `--exclude-brain <conversation-id>` para no afectar el trabajo en curso.
