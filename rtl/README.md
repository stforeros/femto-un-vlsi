# Variantes propias de Verilog

Derivadas de los archivos del curso (`femto_UN/src`, commit `b28ff83`). Cada cambio está marcado con `// EXPERIMENTO` en el código. No son versiones definitivas: son experimentos para comprobar las causas medidas en `docs/`.

| Archivo | Base | Cambio |
|---|---|---|
| `MappedSPIFlash_exp1.v` | `MappedSPIFlash.v` | `clk_div_rise` se activa un ciclo después, para muestrear MISO después del flanco de bajada de SCK |
| `MappedSPIFlash_exp2.v` | `exp1` | además, `CLK` se mantiene en 0 también en el estado `START` |
| `MappedSPIRAM_exp1.v` | `MappedSPIRAM.v` | estado nuevo `ALIGN`: la transacción baja `CS_N` siempre en la misma fase del divisor |

Para simularlas: `scripts/simular_variante.sh` (flash) y `scripts/simular_combo.sh` (flash + RAM).
