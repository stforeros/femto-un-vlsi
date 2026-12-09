#!/usr/bin/env bash
# Simula distintas versiones de MappedSPIFlash.v (historial de git de femto_UN)
# con el testbench del curso y analiza spi_clk / spi_cs_n.
# Rutas ajustables por variables de entorno CURSO, FEMTO y VERSIONES.
set -u
CURSO=${CURSO:-$HOME/repositorio/VLSI/tinytapeout}
FEMTO=${FEMTO:-$HOME/repositorio/femto_UN}
VERSIONES=${VERSIONES:-"705a9c8 b6751f9 b28ff83"}
REPO=$(cd "$(dirname "$0")/.." && pwd)
S=$FEMTO/src
mkdir -p /tmp/versiones
cd "$CURSO" || exit 1
for c in $VERSIONES; do
  echo "== version $c ($(git -C "$FEMTO" log -1 --format=%ad --date=short $c)) =="
  git -C "$FEMTO" show $c:src/MappedSPIFlash.v > /tmp/versiones/MappedSPIFlash_$c.v
  iverilog -DBENCH -DSIM -DPASSTHROUGH_PLL -DBOARD_FREQ=27 -DCPU_FREQ=27 \
    -o /tmp/versiones/sim_$c tt_um_femto_TB.v \
    $S/femto.v $S/femtorv32_quark.v $S/perip_uart.v $S/uart.v $S/perip_mult.v $S/mult.v $S/bram.v \
    /tmp/versiones/MappedSPIFlash_$c.v $S/MappedSPIRAM.v \
    cores/sim_spi_flash/spiflash.v cores/sim_spi_ram/spiram.v \
  && vvp /tmp/versiones/sim_$c > /dev/null \
  && mv tt_um_femto_TB.vcd /tmp/versiones/$c.vcd \
  && python3 "$REPO/scripts/analizar_spi.py" /tmp/versiones/$c.vcd
done
