# sim/

- `run_sim.ps1`: compila y ejecuta con Icarus (Windows, PowerShell). Con `-Waves` abre GTKWave.
- `tb_plantilla.v`: esqueleto de testbench.
- Coloca aquí tus testbenches y los modelos de memoria (`spiflash.v`, `spiram.v`), indicando su origen en `REFERENCIAS.md`.

Equivalente en Linux/WSL:
```bash
iverilog -g2012 -s tb_ejemplo -o build/tb_ejemplo.vvp ../rtl/mi_modulo.v tb_ejemplo.v
vvp build/tb_ejemplo.vvp
gtkwave tb_ejemplo.vcd
```
