# Referencias y origen del material

## Repositorios del curso (base del trabajo)
- femto_UN (RTL del SoC, historial de las versiones del controlador): https://github.com/cicamargoba/femto_UN.git
- VLSI (testbench, modelos de memoria, firmware, documentación de los bugs): https://github.com/cicamargoba/VLSI

## Qué viene de dónde

| Material | Origen |
|---|---|
| RTL de femto_UN, testbench `tt_um_femto_TB.v`, modelos `spiflash.v` y `spiram.v`, `firmware_flash.hex` | Curso |
| Descripción de los bugs 1 a 3 (`bugs_MappedSPIFlash.md`) | Curso |
| Corrección de la flash del commit `b28ff83` | Curso (cicamargoba) |
| Scripts de `scripts/`, mediciones, hallazgo y causa del flanco perdido en la RAM, variantes de `rtl/`, documentos de `docs/` | Propio, con asistencia de Claude |
