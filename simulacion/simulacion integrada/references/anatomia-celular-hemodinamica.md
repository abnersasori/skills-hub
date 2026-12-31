# Anatomía Celular y Hemodinámica (`Anatomy Astra` / `Body Design`)

## Motores fisiológicos integrados directamente
- `@BODY_DESIGN_ASTRA_ROOT@\Source\BodyDesign\Sangre.h` (árbol arterial 1D de 16 segmentos, elastancia doble-Hill, barorreflejo arterial de Ursino, receptores de baja presión y `FMioc` Ca²⁺/ATP).
- `@BODY_DESIGN_ASTRA_ROOT@\Source\BodyDesign\Nervio.h` (neuronas integra-y-dispara y campos de barorreceptores).

## Modelo heurístico de trauma costal y daño por grupos celulares
- **Caja torácica**: 24 costillas (`12` izq + `12` der) con umbral cortical `2.9–3.65 kN`, estado (`intacta`, `fisurada`, `fracturada`, `fijada`) e intrusión en `mm`.
- **8 órganos vitales × 64 grupos celulares = 512 clusters 3D**: Corazón, Pulmón Izq/Der, Hígado, Bazo, Riñón Izq/Der, Cerebro.
- Cada grupo celular mantiene `membrana`, `o2`, `atp`, `lacerado`, `necrotico` y `tasaHemorragiaMlS`.
- **Acoplamiento bidireccional**:
  - Hemorragia activa proporcional a `MAP / 92.0` reduce `Pv` en `Sangre::FCirc` (choque hipovolémico real, ATLS Clases I–IV).
  - La caída de perfusión induce hipoxia y depleción de `ATP` secundaria en órganos no lacerados.
  - En **Sala de Operaciones (Quirófano)**: hemostasia clamp + transfusión O-neg + fijación costal recuperan `Pv`, `MAP` y calman el barorreflejo (`HR`).

## Criterios heredados de `anatomy-astra`
- Situar siempre el órgano en su vecindad antes de aislarlo (Rayos-X transparente).
- Distinguir con claridad modelo aproximado/heurístico de cálculo físico publicado.
- Escala continua en una sola ventana, sin lanzar visores externos redundantes.
