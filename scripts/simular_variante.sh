#!/usr/bin/env bash
# Simula una variante de MappedSPIFlash.v con el testbench del curso y la analiza.
# Uso: ./scripts/simular_variante.sh rtl/MappedSPIFlash_exp1.v exp1
set -u
FLASH=$(realpath "$1"); NOMBRE=$2
CURSO=${CURSO:-$HOME/repositorio/VLSI/tinytapeout}
FEMTO=${FEMTO:-$HOME/repositorio/femto_UN}
REPO=$(cd "$(dirname "$0")/.." && pwd)
S=$FEMTO/src
mkdir -p /tmp/versiones
cd "$CURSO" || exit 1
iverilog -DBENCH -DSIM -DPASSTHROUGH_PLL -DBOARD_FREQ=27 -DCPU_FREQ=27 \
  -o /tmp/versiones/sim_$NOMBRE tt_um_femto_TB.v \
  $S/femto.v $S/femtorv32_quark.v $S/perip_uart.v $S/uart.v $S/perip_mult.v $S/mult.v $S/bram.v \
  "$FLASH" $S/MappedSPIRAM.v cores/sim_spi_flash/spiflash.v cores/sim_spi_ram/spiram.v \
  && vvp /tmp/versiones/sim_$NOMBRE > /dev/null \
  && mv tt_um_femto_TB.vcd /tmp/versiones/$NOMBRE.vcd || exit 1
echo "== $NOMBRE =="
python3 "$REPO/scripts/muestrear_vcd.py" /tmp/versiones/$NOMBRE.vcd femto0.mapped_spi_flash.rdata femto0.mapped_spi_flash.rbusy 12
python3 "$REPO/scripts/analizar_spi.py" /tmp/versiones/$NOMBRE.vcd
python3 "$REPO/scripts/valores_vcd.py" /tmp/versiones/$NOMBRE.vcd femto0.CPU.PC | head -4
