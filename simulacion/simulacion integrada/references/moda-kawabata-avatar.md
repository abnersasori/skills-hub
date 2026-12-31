# Moda Textil Kawabata y Simulación sobre Avatar (`Diseño de Moda`)

## Origen técnico
- Fuente principal: `~/AppData/Local\DisenoDeModa\` (`TelaSimulada.h`, `SolverTelaKawabata.h`, `Colección Fontabella`).
- Moldes DXF en `mm` (capa 1 contorno con margen, capa 14 costura, capa 4 piquetes, capa 7 hilo, capa 8 marcas).

## Integración en `Industry Simulator` (`ModaTextilCuerpo.h`)
- Catálogo activo: `NUBE` (290 g/m²), `SIERRA` (680 g/m² cuero), `POP135` (135 g/m²), `RIP290` (290 g/m²), `SEDA85` (85 g/m²), `OR-BAT` (65 g/m² bata quirúrgica).
- Solver PBD a gravedad real ($9.81\text{ m/s}^2$) con restricciones de estiramiento (la tela jala pero se arruga sin empujar), flexión Kawabata y colisión contra el elipsoide corporal sin penetración.
- Propiedad `atenuacionImpactoPct`: conecta directamente con `AnatomiaCelular::aplicarImpacto`, dejando lista la extensión futura para **chaleco antibalas** y placas balísticas modulares.
