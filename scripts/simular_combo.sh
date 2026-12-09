#!/usr/bin/env bash
# Simula una variante de la flash junto con una variante de la RAM y mide el resultado.
# Uso: ./scripts/simular_combo.sh rtl/MappedSPIFlash_exp2.v rtl/MappedSPIRAM_exp1.v nombre
set -u
FLASH=$(realpath "$1"); RAM=$(realpath "$2"); NOMBRE=$3
CURSO=${CURSO:-$HOME/repositorio/VLSI/tinytapeout}
FEMTO=${FEMTO:-$HOME/repositorio/femto_UN}
REPO=$(cd "$(dirname "$0")/.." && pwd)
S=$FEMTO/src
mkdir -p /tmp/versiones
cd "$CURSO" || exit 1
iverilog -DBENCH -DSIM -DPASSTHROUGH_PLL -DBOARD_FREQ=27 -DCPU_FREQ=27 \
  -o /tmp/versiones/sim_$NOMBRE tt_um_femto_TB.v \
  $S/femto.v $S/femtorv32_quark.v $S/perip_uart.v $S/uart.v $S/perip_mult.v $S/mult.v $S/bram.v \
  "$FLASH" "$RAM" cores/sim_spi_flash/spiflash.v cores/sim_spi_ram/spiram.v \
  && vvp /tmp/versiones/sim_$NOMBRE > /dev/null \
  && mv tt_um_femto_TB.vcd /tmp/versiones/$NOMBRE.vcd || exit 1
V=/tmp/versiones/$NOMBRE.vcd
echo "== $NOMBRE: flash=$(basename $FLASH) ram=$(basename $RAM) =="
M="femto0.mapped_spi_flash.rdata femto0.mapped_spi_flash.rbusy"
python3 "$REPO/scripts/muestrear_vcd.py" $V $M 100000 | sed -n 2p | tr -d "[]' " | tr ',' '\n' > /tmp/versiones/palabras_$NOMBRE.txt
echo "lecturas de flash: $(wc -l < /tmp/versiones/palabras_$NOMBRE.txt) | apariciones de 0x10137 (arranques): $(grep -c '^0x10137$' /tmp/versiones/palabras_$NOMBRE.txt)"
if [ -f /tmp/versiones/palabras_705a9c8.txt ]; then
  N=$(( $(wc -l < /tmp/versiones/palabras_$NOMBRE.txt) )); [ $N -gt 1967 ] && N=1967
  head -$N /tmp/versiones/palabras_705a9c8.txt > /tmp/versiones/_a.txt; head -$N /tmp/versiones/palabras_$NOMBRE.txt > /tmp/versiones/_b.txt
  echo -n "comparacion con la version antigua (primeras $N palabras): "; cmp /tmp/versiones/_a.txt /tmp/versiones/_b.txt && echo "IGUALES"
fi
python3 "$REPO/scripts/analizar_ram.py" $V 0 | sed -n 1p
python3 "$REPO/scripts/analizar_ram.py" $V 0 | grep -E "comandos|flancos SCK|corridas \(|normales \("
python3 "$REPO/scripts/valores_vcd.py" $V femto0.CPU.PC | head -4
