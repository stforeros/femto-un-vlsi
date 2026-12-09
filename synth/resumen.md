# Sintesis generica con Yosys

Comando por archivo: `read_verilog -sv; hierarchy -check; synth; check; stat`. Sin PDK ni flujo de Tiny Tapeout: son celdas logicas genericas, no area ni temporizacion del chip. Logs en `synth/logs/`.

| Variante | Modulo | Sintetiza | Celdas | Flip-flops | Avisos |
|---|---|---|---|---|---|
| flash original (curso) | `MappedSPIFlash` | si | 271 | 91 | 0 |
| flash exp1 | `MappedSPIFlash` | si | 271 | 91 | 0 |
| flash exp2 | `MappedSPIFlash` | si | 272 | 91 | 0 |
| RAM original (curso) | `MappedSPIRAM` | si | 404 | 127 | 0 |
| RAM exp1 (ALIGN) | `MappedSPIRAM` | si | 413 | 128 | 0 |
| RAM exp2 (ALIGN + 32 bits) | `MappedSPIRAM` | si | 415 | 128 | 0 |
