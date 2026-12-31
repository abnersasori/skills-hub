# Visualización PBR, Cine 35mm e Higiene de Disco

## Acabado realista PBR y Cine (`acabado-realista-3d`, `interiores-cine-35mm-sin-render`, `cine-estudio-imagen-multitoma`, `direccion-cine-cobertura-y-ritmo`)
- Materiales con rugosidad, metalicidad y respuesta especular física; pintura automotriz bicapa (`basecoat` pigmentado + `clearcoat` dieléctrico `IOR = 1.52`).
- Al convertir interiores 3D a cine 35mm: usar mapa plano de segmentación sin luz (`0%` luminancia de render) y mantener eje de `180°`, distancia `>= 2.0 m` y reloj monótono creciente.
- En grabación local directa del motor (`--grabar-emergencia`), transmitir RGB por *pipe* a `ffmpeg` con `-vf vflip` (`libx264`, `yuv420p`, `crf 18`).

## Higiene de memoria en Windows (`limpieza-memoria-segura-windows`)
1. ***Pipe* directo, cero volcado masivo** de `.png`/`.ppm`/`.raw`/`.pcm`.
2. **Cero clones de builds o `venv` duplicados**; reusar bibliotecas compiladas y `C:\Python313` / `uv`.
3. **Compresión NTFS** (`compact.exe /c`) en carpetas ASCII pesadas (`.oglab`, `.stl`, `.step`).
4. **Lista sagrada intocable**: chats, `outputs\`, destinos `.lnk`, portafolio humano CAD, Fusion 360, suites FEA/CAD.
5. **Verificación final obligatoria**: `limpieza_memoria.py verify-shortcuts --fix-icons` (`BAD_TARGET=0 | BAD_ICON=0`).
