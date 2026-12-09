# femto-un-vlsi

Trabajo del semestre de VLSI sobre el procesador RISC-V **femto_UN** (FemtoRV32 Quark, Tiny Tapeout, Universidad Nacional de Colombia): pruebas del chip, corrección de fallos en Verilog y simulación de la memoria flash y la RAM SPI.

**Autor:** Steven Leonardo Forero Sanabria
**Contexto:** trabajo desarrollado en equipo durante el semestre; este repositorio documenta mi parte y mis propias corridas.

> Completa cada sección con tus resultados reales. Los marcadores `TODO` indican lo que falta por llenar.

## Alcance (sé honesto aquí)

**1. Hecho y verificado por mí** (corrí la simulación y tengo el resultado)
- TODO: ej. "Simulación del controlador SPI Flash con Icarus Verilog y GTKWave"
- TODO

**2. Hecho en equipo o basado en otros trabajos** (con crédito en `REFERENCIAS.md`)
- TODO: ej. "RTL base del procesador y modelos de memoria (curso)"
- TODO

**3. No realizado**
- Pruebas en FPGA o sobre el chip fabricado (no se hicieron por mi parte; ver `REFERENCIAS.md` para quienes sí las documentaron).

## Contexto técnico

El chip fabricado tenía fallos en los controladores SPI, documentados en el repositorio del curso (cicamargoba/VLSI, sección 10):

1. La flash se lee con 65 flancos de SCK y hay skew entre CS y SCK.
2. La lectura de la RAM captura 31 bits en vez de 32.
3. La escritura en la RAM se envía sin el comando WREN previo.

Detalle de lo que yo observé y corregí: `docs/bugs.md`.

## Estructura

```
rtl/        Verilog del diseño (con comentarios de qué se cambió)
sim/        Testbenches, modelos de memoria y script de simulación
firmware/   Programas de prueba en ensamblador RISC-V
synth/      Script de Yosys y logs de síntesis
docs/       Guía de Windows, bugs encontrados, resultados y capturas
```

## Cómo reproducir (Windows)

Ver `docs/guia_windows.md` para instalar las herramientas. Luego, desde PowerShell en la raíz del repo:

```powershell
.\sim\run_sim.ps1 -Top tb_ejemplo -Files rtl\mi_modulo.v,sim\tb_ejemplo.v
.\synth\run_synth.ps1 -Top mi_modulo
```

## Resultados

Ver `docs/resultados.md`.

## Herramientas

Icarus Verilog, GTKWave y Yosys (versiones: TODO, se ven con `iverilog -V` y `yosys -V`).

## Créditos

Ver `REFERENCIAS.md`.
