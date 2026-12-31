# Encapsulación e Inter-Industria (`Industry Simulator`)

## Contratos compartidos (`ContratoIndustria.h`)
- **`AppId`**: 14 aplicaciones unificadas, cada una con un único botón en la barra superior (`y = 5`).
- **`OrdenCorteCNC`**: puente directo `Furniture Design → FabricaCarpinteriaCNC` (`2440×1220×18 mm`, paneles, cazoletas Ø35 mm, comandos G-code).
- **`PrendaModaSpec`**: puente `Fábrica Textil → Tienda Fontabella → Avatar PBD → AnatomiaCelular` (`atenuacionImpactoPct`).
- **`EstadoEmergencia`**: máquina de estados de trauma (`Normal → Accidente → Hemorragia → Ambulancia → LlegadaHospital → Quirofano → Estabilizado`).

## Grafo Inter-Industria (`GrafoInterIndustria.h`)
10 industrias y 22 aristas direccionales con propagación iterativa de disponibilidad y simulación de paros en cascada:
- `Civil` provee naves, energía y accesos a Carpintería, Autos, Cohetes, Hospital y Moda.
- `Circuitos` provee drivers STEP/AVR, ECU `14.7:1`, aviónica, PID de drones y monitores ECG de quirófano.
- `Furniture ↔ Carpintería CNC` intercambia órdenes de corte y tableros mecanizados.
- `Moda & Textil` surte batas estériles al Hospital, tapicería a Autos y telas Kawabata a Furniture.
- `Autos` provee ambulancias al Hospital; `Barco FEA` transporta etapas hacia `Cohetes`; `Robótica` suelda chasis en `Autos`.

## Integración sin duplicación
- El ejecutable `IndustrySimulator.exe` se compila en `~/Documents/Industry Simulator\` reutilizando `nucleo`, `recorrido`, `manifold_t3`, `barco_nucleo.dll` y los recursos de `Claude Hipersimulator\hiper-simulador\`.
- Todo código específico en `hiper-simulador` está aislado bajo `#ifdef INDUSTRY_SIMULATOR` para no alterar `Claude Hipersimulator.exe`.
