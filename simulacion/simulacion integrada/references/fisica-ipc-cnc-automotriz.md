# Física Real IPC, CNC, Automotriz y Cohetes

## Reglas comunes (de `automotive-design-fisica-1a1-ipc`, `diseno-motor-fabricacion-ipc-rag`, `naomi-cad-causal-simulation`, `ensamblajes-fisicos-causales`)
1. **Cero animaciones falsas**: todo contacto y movimiento nace de gravedad ($g = 9.81\text{ m/s}^2$), inercia, barrera IPC $C^2$ (Li et al. 2020), CCD y fricción real.
2. **Automotriz & Motor 4T**:
   - Masa/inercia integrada desde malla FEA (`1,525 kg`, reparto `61.3% / 38.7%`).
   - Neumático con advección convectiva del cepillo 2D (Pacejka Cap. 3) y amortiguamiento digresivo KYB.
   - Culata *Pent-Roof* `25.2°` 16V, cunas semicirculares en `U` (`Toyota 2AR-FE` Ø55/59 mm `Al-Sn-Si`) sobre banco anclado a `y = 0`.
   - Elasto-IPC en caja `5V+R` `SAE 8620H` ($m_n = 3.75\text{ mm}, b = 36\text{ mm}$) — prohibido desactivar IPC si algo se traba.
   - Lazo estequiométrico `14.7:1` con firmware AVR (`EcuEstequiometrica147.ino/.hex`).
3. **Cohetes (`Rocket Design`)**: cámara, inyector, tobera, turbobomba, tanques criogénicos LOX/RP-1 y vuelo orbital en pantalla aislada.
4. **Carpintería CNC (`FabricaCarpinteriaCNC.h` + `CorteTableros` + `nucleo::cnc::Cnc`)**:
   - 4 máquinas CNC modernas con husillo, límites de carrera, surcos de corte y viruta física.
   - Firmware `naomiCNC` / drivers `STEP/DIR` y despiece optimizado de tableros `2440×1220×18 mm`.
5. **Hardware virtual conectado**: Dron (`DroneVueloPID`), Stewart (`StewartControl.hex`), Micro Duck (`XgoDuckServos`).
