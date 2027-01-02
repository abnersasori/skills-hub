<!-- RULE:LIMPIEZA-MEMORIA-SEGURA-WINDOWS -->
# REGLA PRINCIPAL OBLIGATORIA — HIGIENE DE MEMORIA EN DISCO + RETOMA RÁPIDA DE CONTEXTO (`limpieza-memoria-segura-windows`)

Antes de empezar cualquier tarea pesada (código, compilación, video, Unreal, simulación, CAD o agentes) y antes de cerrar la sesión, **TODO agente (Codex, Claude Code, Gemini/Antigravity) DEBE leer y cumplir** el skill **`limpieza-memoria-segura-windows`**:
- **Skill (`SKILL.md`):** `~/.gemini\config\skills\limpieza-memoria-segura-windows\SKILL.md` (copia sincronizada en `@SKILLS_HUB_ROOT@\Skills de manejo de memoria\limpieza-memoria-segura-windows\SKILL.md`, `~/.claude/skills/`, `~/.codex/skills/` y `.agents/skills/`).
- **CLI verificado (`uv run`):** `~/.gemini\config\skills\limpieza-memoria-segura-windows\scripts\limpieza_memoria.py` (`audit`, `clean-ai`, `clean-unreal`, `clean-caches`, `dedup`, `compress`, `verify-shortcuts`, `full-safe`).

### 1. Retoma Rápida del Contexto de la App (al iniciar cualquier chat)
1. Leer primero `AGENTS.md`, `CLAUDE.md`, `GEMINI.md` o `SKILL.md` en la raíz de la solución actual y comprobar el destino real del acceso directo `.lnk` en `~/Desktop\` para trabajar sobre el ejecutable/carpeta viva (nunca clonar la app ni crear copias paralelas).
2. Revisar qué archivos existen en `outputs\` y `scripts\` para retomar exactamente donde quedó el último avance sin rehacer trabajo ni duplicar activos.

### 2. Protocolo Obligatorio de Higiene de Disco (Cero Basura Acumulada)
1. ***Pipe* directo, cero volcado masivo:** usar `ffmpeg -i -` o salida comprimida directa; prohibido dejar miles de `.png`/`.ppm` o gigabytes de `.pcm`/`.raw`/`.npy` en `work\` o `scratch\`. Si un paso requiere intermedios, borrar ese lote apenas quede verificado el entregable en `outputs\`.
2. **Cero clones de builds o `venv` duplicados:** jamás copiar proyectos Unreal completos (`30–60 GB`) ni crear `venv` nuevos (`5–8 GB`) dentro de `work\`. Reusar `C:\Python313` / `uv` y purgar *staging* al terminar.
3. **Compresión NTFS en archivos ASCII grandes:** aplicar `compact.exe /c` a carpetas con `.oglab` (`~91%` ahorro), `.stl`, `.step`, `.f32` o `.blend`.
4. **Lista Sagrada Intocable (PROHIBIDO borrar):** historial y contexto de chats (`.claude\projects`, `.codex\sessions`, `thread_history_1.sqlite`, `.codex\generated_images`, `.gemini\antigravity\conversations`, `transcript*.jsonl`), archivos de código/texto/JSON/MD `<= 5 MB` dentro de `work\`/`scratch\`, carpetas `outputs\`, `NO_BORRAR\`, `FINAL\`, `ENTREGABLES\`, `IMAGENES_CLAVE\`, cualquier carpeta con archivo candado `.NO_BORRAR` / `NO_BORRAR.txt`, `.codex\.chatgpt-projects`, destinos de `.lnk` del Escritorio, portafolio humano (`~/Documents\proyectos`), Fusion 360, suites CAD/FEA y `C:\pagefile.sys`.
5. **Auto-limpieza al cerrar:** antes de dar por terminada una tarea pesada, purgar los binarios temporales propios (sin tocar imágenes útiles/curadas ni `outputs\`) y verificar `verify-shortcuts` (`BAD_TARGET=0 | BAD_ICON=0`).
6. **Versión final autocontenida (`FINAL\` + `MANIFEST_VIVO.json`):** al cerrar una versión funcional de una app, dejar el `.exe` junto a todos sus activos (`.glb`, `.bc7`, `datos\`, `recursos\` — prohibido leer rutas sueltas de `work\`/`taller-*`), crear `MANIFEST_VIVO.json` + `.NO_BORRAR` en esa carpeta final y nunca borrar modelos 3D/CAD (`.glb`, `.fbx`, `.blend`, `.3dm`, `.sldprt`, `.step`, `.stl`).

---

## Contexto de esta Solución (`Skills Hub` — Vitrina Visual + Lector PDF)
- **Acceso directo vivo:** `@SKILLS_HUB_ROOT@.lnk` → `C:\Python313\pythonw.exe "@SKILLS_HUB_ROOT@\SkillsHub.pyw"`.
- **Estructura:** `SkillsHub.pyw` (app Tkinter + Pillow + `pypdf` 7.4.2 + copiado nativo Windows `CF_HDROP` `Ctrl+V` por skill individual), `vitrina_meta.json`, `assets\` (íconos `.ico` y portadas 16:9), `Skills de manejo de memoria\limpieza-memoria-segura-windows\` (`SKILL.md` + `scripts\limpieza_memoria.py`).
- **Validación obligatoria sin romper nada:** `python "@SKILLS_HUB_ROOT@\SkillsHub.pyw" --smoke-test` (debe imprimir `SMOKE_OK` con `clip_files>=2`).

### Vitrinas y acceso del escritorio

- El único icono visible de Skills es `Skills.lnk`. La carpeta oculta `Skills` contiene el programa, los recursos y las vitrinas. Conservar esta ruta y el acceso existente al actualizar el programa.
- Para incorporar una habilidad, usar la jerarquía de carpetas de la propia vitrina. `arbol_vitrinas.py` reconoce las subcarpetas, la descripción en `.vitrina.json` y las habilidades con `SKILL.md`.
- [Vista paralela](skill%20de%20realidad%20aumentada/skill%20paralax/furniture-design-vista-paralela/SKILL.md) se encuentra en **skill de realidad aumentada → skill paralax**. El botón y el lector abren el mismo video de Casa 7 en Videos.
- La opción adicional `--smoke-test --sin-portapapeles` comprueba el paquete CF_HDROP en memoria y conserva el portapapeles de Windows.
