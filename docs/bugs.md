# Bugs del chip fabricado y correcciones

Los defectos SPI están documentados en el repositorio del curso (cicamargoba/VLSI, sección 10, y `tinytapeout/bugs_MappedSPIFlash.md`). Aquí va lo que medí yo en simulación RTL.

## Bug 1: Flash con 65 flancos de SCK y skew entre CS y SCK

- **Módulo:** `MappedSPIFlash.v` (`femto_UN/src`).
- **Cómo lo medí:** testbench `tt_um_femto_TB.v` del curso, 18,9 ms simulados, con distintas versiones de `MappedSPIFlash.v` tomadas del historial de git. Análisis del VCD con `scripts/analizar_spi.py`; el conjunto se reproduce con `scripts/comparar_versiones.sh`. Salida guardada en `docs/comparacion_versiones_flash.txt`.
- **Resultado en las versiones anteriores a la corrección** (`705a9c8`, 2025-10-22, y `b6751f9`, 2025-10-31; ambas dan lo mismo), sobre 1967 lecturas:
  - 65 flancos de bajada de `spi_clk` por lectura en todas (64 "dentro" + 1 coincidente con la bajada de CS en 473 de ellas).
  - Un flanco de subida de SCK en el mismo instante en que CS sube, en las 1967.
  - Retardo de CS bajando al primer flanco de subida de SCK: 0 ns en 244 lecturas (setup nulo), 40 ns en 1250 y 80 ns en 473.
  - `spi_clk` oscila con CS en alto (28374 flancos de subida fuera de las lecturas).
- **Resultado con la versión corregida** (`b28ff83`, 2026-09-28), sobre 2426 lecturas: 64 flancos de subida y 64 de bajada en todas, ningún flanco coincide con un cambio de CS, retardo CS→SCK constante de 80 ns. Quedan 33 flancos de subida con CS en alto, por explicar.
- **Advertencia:** con la versión corregida (`b28ff83`), en este testbench, el controlador entrega los datos desplazados un bit. Muestreando `rdata` cuando `rbusy` baja (`scripts/muestrear_vcd.py`), las dos primeras lecturas dan `0x8080801b` y `0x81808009` en lugar de `0x00010137` y `0x03010113` (el mismo flujo de bits retrasado una posición); las siguientes son `x`. El PC salta a `0xf0801c` tras `0x4`. Con las versiones antiguas las 12 primeras lecturas coinciden con el `.hex`. Lo que queda verificado de la corrección es solo el timing de SCK. Causa: en estudio (modelo `spiflash.v` o corrección incompleta).
- **Experimento 1 (propio):** en una copia (`rtl/MappedSPIFlash_exp1.v`) cambié `clk_div_rise <= (div_counter == divisor/2)` por `(div_counter == divisor)`, de modo que MISO se muestrea un ciclo del sistema después del flanco de bajada de SCK y no en el mismo instante. Resultado: las lecturas 1 y 3 a 12 coinciden con el `.hex` (la 2 dio `0x4`, por investigar), el PC avanza 0x0, 0x4, 0x8... (102 direcciones) y SCK no oscila con CS en alto. Efectos secundarios: en las 1206 lecturas hay un flanco de subida de SCK simultáneo con la subida de CS, y en 73 un flanco de bajada simultáneo con la bajada de CS. Hipótesis (por confirmar): el controlador corregido muestrea MISO en el mismo instante en que SCK baja y el modelo cambia el bit, de ahí el desplazamiento de un bit.
- **Experimento 2 (propio):** `rtl/MappedSPIFlash_exp2.v` = experimento 1 + `CLK` se mantiene en 0 también en el estado `START` (condición `if (!reset || state == WAIT_STRB || state == START)` en el bloque de `CLK`). Resultado sobre 1318 lecturas: las 12 primeras palabras coinciden con el `.hex`; 64 flancos de subida y 64 de bajada por lectura, ninguno simultáneo con cambios de CS; retardo CS→SCK constante de 80 ns; 0 flancos con CS en alto; el PC avanza al inicio. **Pero al comparar la secuencia completa de palabras con la versión antigua (`705a9c8`), exp2 diverge en la palabra 132: tras un `ret` salta a la dirección 0 y el firmware reinicia cada 131 palabras (22 apariciones de `0x10137` frente a 2). Es decir, la lectura SPI es correcta pero el sistema no ejecuta el programa completo.** Causa (medida, ver 'Hallazgo propio: RAM' más abajo): la lectura de la RAM previa al `ret` llega con comando y dirección desplazados un bit y entrega `0x80000000`; ese defecto está también en la versión antigua y exp2 solo lo hace más frecuente. Limitación: simulación RTL con el modelo `spiflash.v` del curso, sin pruebas en hardware.
- **Corrección (según el diff de `b6751f9` a `b28ff83`):** (1) `CLK` y el divisor de reloj se ponen a 0 mientras la FSM espera en `WAIT_STRB`, lo que detiene la oscilación de SCK con CS en alto; (2) en `SEND`, `snd_bitcount` arranca en 31 y la condición de salida pasa de `== 1` a `== 0`; (3) `RECEIVE` avanza con una señal nueva, `clk_div_rise` (pulso a mitad del periodo del divisor), en lugar de `clk_div`, y termina cuando `rcv_bitcount == 1` capturando ese último bit, en vez de esperar a `== 0`. Mi interpretación: la versión antigua hacía una iteración de recepción de más, que es el ciclo extra del curso.
- **Autoría:** medición y análisis, míos. La corrección es el commit `b28ff83` de `cicamargoba` (2026-09-28) en femto_UN; no la escribí yo.
- **Limitación:** es simulación RTL. El efecto en el chip real (leer 0x06 en lugar de 0x03) lo documentan otros trabajos con pruebas en hardware, no este.
- **Capturas:** TODO (`docs/img/`).

## Bug 2: RAM captura 31 bits
(Del curso: el controlador termina antes y el bit 31 queda con el valor anterior.)
- TODO

## Bug 3: Escritura sin WREN
(Del curso: el controlador envía WRITE sin WREN previo; el modelo de simulación lo ocultaba.)
- TODO


## Hallazgo propio: transacciones de la RAM con un flanco de SCK perdido
- **Qué se mide** (`scripts/analizar_ram.py`, VCD de la simulación del curso): algunas transacciones llegan con **un flanco menos** (escritura con 64 en vez de 65, lectura con 63 en vez de 64). Comando y dirección quedan desplazados un bit (`0x3`->`0x6`, `0x2`->`0x4`, `0x2c`->`0x58`, `0x30`->`0x60`), así que la RAM no hace lo que el controlador pidió.
- **Cuántas:** 7 de 116 (versión antigua de la flash) y 70 de 302 (exp2).
- **De qué depende:** SCK de la RAM corre libre con periodo de 440 ns mientras CS está en alto. Las transacciones normales tienen la primera subida a 40-240 ns de la caída de CS; las corridas, a 0 ns o a 280-400 ns. La separación es total en las dos versiones.
- **Consecuencia en exp2:** una lectura corrida entrega `0x80000000` (cable `0x0`, con el bit 31 obsoleto del Bug 2) y el `ret` salta a la dirección 0 (reinicio cada 131 palabras). No medí el valor de `ra`; que el PC de 0 salga de descartar los bits altos de `0x80000000` es una hipótesis sin comprobar.
- **Causa** (deducida del código y confirmada con el experimento de abajo): en `MappedSPIRAM.v` el reloj `CLK` corre libre (cambia con `div_counter==5` y `==10`, periodo de 11 ciclos = 440 ns) y `CS_N` baja cuando `WAIT_INST` ve `rd`/`wr`, en cualquier fase. Si la primera subida de `CLK` queda a 7 ciclos o más (280 ns) de la caída de CS, el primer desplazamiento (`clk_div`, con contador en 0) ocurre antes de esa subida: el primer bit de MOSI sale sin muestrearse y la transacción pierde un flanco. El umbral que predice el código (240 ns bien, 280 ns mal) es el que se midió.
- **Corrección propia** (`rtl/MappedSPIRAM_exp1.v`): estado nuevo `ALIGN`. `WAIT_INST` ya no baja `CS_N`; `ALIGN` espera `div_counter == 1` y entonces baja CS, así toda transacción empieza en la misma fase. `rbusy`/`wbusy` se activan igual que antes.
- **Resultado** (flash `exp2` + RAM `exp1`, corrida `combo1`, `docs/combo1_salida.txt`): 0 de 116 transacciones corridas (antes 7 y 70); retardo CS->SCK constante de 160 ns en las 116; sin reinicios del firmware (2 apariciones de `0x10137`, las del arranque); 163 valores distintos del PC, como la versión antigua. Con `scripts/comparar_secuencias.py`, la secuencia de palabras de la flash coincide con la de la versión antigua en las 1563 posiciones completas (la 1564.ª era una lectura cortada por el fin de la simulación), tras colapsar las vueltas de los bucles de espera; el control con `exp2` sola diverge en la posición 102.
- **Limitaciones:** simulación RTL con el modelo del curso, sin hardware; la comparación ignora cuántas veces gira cada bucle de espera y no compara datos de RAM ni la salida de la UART.
- **Autoría:** ejecución de las simulaciones y mediciones mías; el diagnóstico, los scripts y la variante `ALIGN` los desarrollé con asistencia de Claude (IA).
- **Sin resolver:** el bit de más en las escrituras (65 flancos) y una lectura de `combo2` que sigue con valores `x`.
- **Aparte, también medido:** las 53 y 112 escrituras normales llevan 33 bits de datos (65 flancos); la RAM se queda con los primeros 32. Ninguna escritura va precedida de un WREN real (el comando `0x6` que aparece en exp2 es una lectura corrida, no un WREN). Las lecturas normales llevan 32 bits en el cable.


## Bug 2 (RAM captura 31 bits en lectura): medido y corregido en simulación
- **Qué se mide** (`scripts/comparar_rdata.py`): se compara el dato que viaja por MISO con el `rdata` del controlador. Los bits 30 a 0 coinciden siempre; el **bit 31** a veces no (cable `0x30` -> `rdata` `0x80000030`; cable `0xffffffff` -> `0x7fffffff`). Lecturas con `rdata` distinto del cable: 18 de 56 (antigua), 7 de 56 (`combo1`), 21 de 120 (`exp2`).
- **Causa:** `RECEIVE` sale con `rcv_bitcount <= 1`, así que hace 31 desplazamientos, y el primer bit de datos se presenta antes de que el controlador empiece a muestrear. `rdata[31]` queda con el bit 0 del `rdata` anterior, empujado por `{rcv_data[30:0], MISO}`. Predicción "`rdata` = cable sin bit 31, con bit 31 = bit 0 del `rdata` anterior": acierta en 54 de 54 (antigua), 54 de 54 (`combo1`), 120 de 120 y 10 de 10 corridas (`exp2`).
- **Corrección propia** (`rtl/MappedSPIRAM_exp2.v`, sobre `exp1`): captura el bit 0 en el evento de la transición `SEND`->`RECEIVE` y sale de `RECEIVE` con `rcv_bitcount == 0`. La longitud en el cable no cambia (64 flancos en lecturas).
- **Resultado** (`combo2` = flash `exp2` + RAM `exp2`, `docs/combo2_salida.txt`, `docs/rdata_combo2.txt`): 55 de 56 lecturas con `rdata` igual al cable y una con `x`; 0 transacciones corridas; 160 ns constantes de CS a SCK. Con `scripts/comparar_secuencias.py`, la secuencia de palabras de la flash coincide con la de `combo1` en las 1563 posiciones comunes y `combo2` avanza más; contra la versión antigua también coincide en 1563 posiciones.
- **Limitaciones:** simulación RTL con el modelo `spiram.v` del curso; la temporización del primer bit de datos del esclavo es la de ese modelo, no necesariamente la de un chip real.
- **Autoría:** ejecución mía; diagnóstico, script y variante desarrollados con asistencia de Claude (IA).


## Comprobación final: salida de la UART
- **Qué se mide** (`scripts/decodificar_uart.py`): se decodifica la línea `uart_tx` del VCD (8N1; el ancho de bit, 8320 ns, se mide en el propio VCD) y se compara el texto entre versiones.
- **Resultado:** la versión antigua, `combo1` y `combo2` imprimen el mismo texto de 12 caracteres, sin errores de formato. `exp2` con la RAM original, que reinicia el firmware, imprime `IN\n` diez veces: la UART refleja el reinicio y el decodificador detecta diferencias reales.
- **Limitaciones:** simulación RTL de 18,9 ms con los modelos del curso; solo se ve lo que el firmware imprime en ese tiempo; no interpreto el texto porque solo tengo el `.hex` del firmware.
- **Autoría:** ejecución mía; script y análisis desarrollados con asistencia de Claude (IA).
