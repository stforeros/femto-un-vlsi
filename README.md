# femto-un-vlsi: bugs del SPI de femto_UN, medidos en simulación y con correcciones propias

Trabajo del semestre de VLSI (UNAL) sobre **femto_UN**, un SoC RISC-V (FemtoRV32 Quark) con UART y controladores SPI para flash y RAM, pensado para Tiny Tapeout. El chip tuvo fallos de fábrica en esos controladores; algunos se pueden corregir en Verilog. Este repositorio **mide** esos fallos en simulación, encuentra su causa en el código y prueba correcciones propias.

## Alcance

**Hecho por mí en este repositorio**
- Simulé con Icarus Verilog el SoC con el testbench del curso, y analicé los VCD con scripts propios (`scripts/`).
- Medí el bug de la flash en tres versiones del controlador y los de la RAM (flanco perdido, Bug 2 y Bug 3); deduje sus causas en el código y las comprobé con experimentos.
- Probé cuatro variantes de Verilog (`rtl/`): dos para la flash y dos para la RAM.

**Hecho por el curso o por el equipo (no es mío)**
- El diseño de femto_UN, el testbench, los modelos de memoria, el firmware y la documentación de los tres bugs.
- La corrección de la flash del commit `b28ff83` (autor: cicamargoba).

**No hecho**
- Pruebas en FPGA ni en el chip fabricado.
- Síntesis con el flujo de Tiny Tapeout (PDK sky130) con área y temporización reales: solo hice síntesis genérica con Yosys (ver `synth/`).
- Simulación con temporización real (post-síntesis): todo es simulación **RTL** con el modelo de memoria del curso.
- Corrección del Bug 3 (escritura sin WREN) ni del bit de más en las escrituras de la RAM.

## Resultados principales

| | Qué se encontró | Evidencia |
|---|---|---|
| Flash, versiones antiguas | 65 flancos de bajada de SCK por lectura y una subida de SCK simultánea con la subida de CS en todas | `docs/comparacion_versiones_flash.txt` |
| Flash, versión corregida del curso (`b28ff83`) | Con este testbench entrega los datos **desplazados un bit** y el CPU se sale del programa | `docs/bugs.md` |
| Flash, variante propia `exp2` | Datos correctos, 64/64 flancos, retardo CS->SCK constante (con la RAM original el firmware reinicia; ver las filas de RAM) | `docs/resultados.md` |
| RAM, controlador original | **Algunas transacciones pierden un flanco** (7 de 116; 70 de 302 con `exp2`) y comando y dirección llegan desplazados un bit | `docs/bugs.md`, `docs/ram_*.txt` |
| RAM, causa | `CLK` corre libre y `CS_N` baja en una fase cualquiera; si la primera subida cae a 0 ns (simultánea con la bajada de CS) o a 280 ns o más de ella, se pierde un flanco | `docs/bugs.md` |
| RAM, variante propia `ALIGN` | 0 de 116 transacciones corridas; el programa ejecuta la misma secuencia de instrucciones que la versión antigua (sin contar las vueltas de los bucles de espera) | `docs/combo1_salida.txt` |
| RAM, Bug 2 | `rdata[31]` toma el bit 0 del `rdata` anterior (se capturan 31 bits); la predicción acierta en 238 de 238 lecturas | `docs/bugs.md`, `docs/rdata_*.txt` |
| RAM, Bug 3 (escritura sin WREN) | En ninguna versión hay un WREN antes de las escrituras; el modelo de simulación las acepta igual. Sin corrección | `docs/bugs.md` |
| RAM, variante propia con captura de 32 bits (`combo2`) | 0 de 56 lecturas con `rdata` distinto del cable (antes 7 en `combo1`); queda una lectura con `x` sin explicar | `docs/combo2_salida.txt` |
| Salida de la UART | La antigua, `combo1` y `combo2` imprimen el mismo texto (12 caracteres); `exp2` con la RAM original reinicia y repite `IN` 10 veces | `docs/uart_*.txt` |
| Síntesis genérica con Yosys | Las seis versiones (2 originales del curso y 4 propias) sintetizan sin errores ni avisos. Costo de las correcciones: flash 271 -> 272 celdas (`exp2`), RAM 404 -> 415 (`exp2`, +2,7 %) | `synth/resumen.md`, `synth/logs/` |

Detalle, límites y lo que sigue sin explicar: `docs/bugs.md` y `docs/resultados.md`. Diagramas de estados de la RAM y netlists: `docs/diagramas.md`.

## Capturas de GTKWave

Transacción de RAM **corrida** (`exp2`, a los 1836,6 µs): SCK sube en el mismo instante en que CS baja. Ese flanco no cuenta dentro de la transacción: se miden 63 flancos en vez de 64 y el comando se decodifica como `0x6` en lugar de `0x3`. Línea de tiempo en texto: `docs/ventana_ram_corrida_exp2.txt`.

![RAM corrida](docs/img/ram_corrida_exp2.png)

Transacción **normal** (`combo1`, a los 237,9 µs): la primera subida de SCK llega 160 ns después de bajar CS. Antes de que CS baje, SCK corre libre con periodo de 440 ns. Línea de tiempo: `docs/ventana_ram_normal_combo1.txt`.

![RAM normal](docs/img/ram_normal_combo1.png)

Este ejemplo es de la familia de 0 ns; las demás transacciones corridas (280 a 400 ns de retardo) pierden el flanco por otro mecanismo, descrito en `docs/bugs.md`.

## Limitaciones y pendientes

- Todo es simulación RTL con los modelos de memoria del curso; la temporización del primer bit de datos y la aceptación de escrituras sin WREN son las de esos modelos, no necesariamente las de un chip real.
- La síntesis es genérica (`synth` de Yosys, sin PDK ni temporización): los recuentos de celdas comparan variantes entre sí, no dan área ni frecuencia en el chip.
- Las variantes de `rtl/` son experimentos para comprobar causas, no versiones definitivas ni probadas en hardware.
- Sin explicar: el bit de más en las escrituras de la RAM (65 flancos en vez de 64) y una lectura de `combo2` con valores `x`.
- No interpreto el texto que imprime el firmware: solo tengo su `.hex`, no el código fuente.

## Estructura

- `scripts/`: análisis de VCD y simulación (`analizar_spi.py`, `analizar_ram.py`, `muestrear_vcd.py`, `valores_vcd.py`, `comparar_secuencias.py`, `comparar_rdata.py`, `decodificar_uart.py`, `ventana_gtkwave.py`, `comparar_versiones.sh`, `simular_variante.sh`, `simular_combo.sh`).
- `rtl/`: variantes propias (ver `rtl/README.md`).
- `docs/`: bugs, resultados y salidas de las corridas.
- `docs/diagramas.md` y `docs/diagramas/`: diagramas de estados de la RAM (original y `exp2`), netlists de Yosys y sus fuentes `.dot`.
- `firmware/`: nota sobre el firmware usado (ver `firmware/README.md`).
- `synth/`: síntesis genérica con Yosys (`scripts/sintetizar.py`), con un log por archivo.

## Cómo reproducir

Requisitos: `iverilog`, `python3`, `git` (y `gtkwave` y `yosys` opcionales). Los scripts esperan los repositorios del curso en `~/repositorio`; se pueden mover con las variables `CURSO` y `FEMTO`.

```bash
mkdir -p ~/repositorio && cd ~/repositorio
git clone https://github.com/cicamargoba/femto_UN.git femto_UN
git clone https://github.com/cicamargoba/VLSI VLSI
git clone https://github.com/stforeros/femto-un-vlsi.git
cd femto-un-vlsi

./scripts/comparar_versiones.sh                                  # flash: tres versiones del curso
./scripts/simular_variante.sh rtl/MappedSPIFlash_exp2.v exp2     # flash propia
./scripts/simular_combo.sh rtl/MappedSPIFlash_exp2.v rtl/MappedSPIRAM_exp1.v combo1   # flash + RAM con ALIGN
./scripts/simular_combo.sh rtl/MappedSPIFlash_exp2.v rtl/MappedSPIRAM_exp2.v combo2   # ... + captura de 32 bits
python3 scripts/comparar_rdata.py /tmp/versiones/combo2.vcd        # Bug 2: dato del cable contra rdata
python3 scripts/decodificar_uart.py /tmp/versiones/combo2.vcd      # salida de la UART
python3 scripts/sintetizar.py                                       # síntesis genérica con Yosys

# comparar la secuencia de instrucciones contra la version antigua
M="femto0.mapped_spi_flash.rdata femto0.mapped_spi_flash.rbusy"
python3 scripts/muestrear_vcd.py /tmp/versiones/705a9c8.vcd $M 100000 | sed -n 2p | tr -d "[]' " | tr ',' '\n' > /tmp/versiones/palabras_705a9c8.txt
python3 scripts/comparar_secuencias.py /tmp/versiones/palabras_705a9c8.txt /tmp/versiones/palabras_combo1.txt
```

Los resultados se obtuvieron con `femto_UN` en el commit `b28ff83` y `VLSI` en `cf2d062`; `comparar_versiones.sh` necesita el historial completo de `femto_UN` (clon no superficial). Las salidas intermedias quedan en `/tmp/versiones/`.
