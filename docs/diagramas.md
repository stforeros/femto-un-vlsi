# Diagramas

## Diagrama de estados de la RAM, controlador original

![FSM de la RAM, original](img/fsm_ram_original.png)

Diagrama de estados de `MappedSPIRAM.v` (versión original del curso), **dibujado a partir del código; no lo genera ninguna herramienta**. En rojo, los dos puntos que causan los defectos medidos: `CS_N` baja en una fase cualquiera del reloj libre (flanco perdido, ver `bugs.md`) y `RECEIVE` hace solo 31 desplazamientos (Bug 2).

## Diagrama de estados de la RAM, variante propia `exp2`

![FSM de la RAM, exp2](img/fsm_ram_exp2.png)

Mismo dibujo para `rtl/MappedSPIRAM_exp2.v`. En azul, lo que cambia: el estado nuevo `ALIGN`, que baja `CS_N` siempre en la misma fase del divisor, y la captura del bit 0 en la transición de `SEND` a `RECEIVE`, que completa los 32 bits.

## Netlists generadas por Yosys (RAM)

![Netlist RAM original](img/rtl_ram_original.svg)
![Netlist RAM exp2](img/rtl_ram_exp2.svg)

Generadas por Yosys (`read_verilog; hierarchy; proc; opt; show`) a partir de `MappedSPIRAM.v` original y de `rtl/MappedSPIRAM_exp2.v`. Se incluyen como constancia de que la herramienta procesó ambas versiones. A este tamaño **no están pensadas para leerse**: son registros, multiplexores y comparadores sin nombres de señal intermedios (el SVG se puede ampliar en el navegador). No son una síntesis con las celdas de un chip real; para eso ver `synth/resumen.md`.

## Regenerar las imágenes

Requisitos: `graphviz` y `yosys`. Las fuentes `.dot` están en `docs/diagramas/`.

```bash
dot -Tpng -Gdpi=130 docs/diagramas/fsm_ram_original.dot -o docs/img/fsm_ram_original.png
dot -Tpng -Gdpi=130 docs/diagramas/fsm_ram_exp2.dot -o docs/img/fsm_ram_exp2.png
yosys -q -p "read_verilog -sv rtl/MappedSPIRAM_exp2.v; hierarchy -top MappedSPIRAM; proc; opt; show -format dot -prefix docs/diagramas/rtl_ram_exp2 MappedSPIRAM"
dot -Tsvg docs/diagramas/rtl_ram_exp2.dot -o docs/img/rtl_ram_exp2.svg
```
