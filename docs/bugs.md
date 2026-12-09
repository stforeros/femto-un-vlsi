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
- **Corrección (según el diff de `b6751f9` a `b28ff83`):** `CLK` se fuerza a 0 mientras la FSM está en `WAIT_STRB`; `snd_bitcount` pasa de 32 a 31 y la condición de salida de `SEND` de `== 1` a `== 0`; se agrega la señal `clk_div_rise`. TODO: revisar el cambio en el estado `RECEIVE` (el diff se cortó).
- **Autoría:** medición y análisis, míos. La corrección es el commit `b28ff83` del repositorio femto_UN (TODO: autor con `git log -1 --format=%an b28ff83`); no la escribí yo.
- **Limitación:** es simulación RTL. El efecto en el chip real (leer 0x06 en lugar de 0x03) lo documentan otros trabajos con pruebas en hardware, no este.
- **Capturas:** TODO (`docs/img/`).

## Bug 2: RAM captura 31 bits
(Del curso: el controlador termina antes y el bit 31 queda con el valor anterior.)
- TODO

## Bug 3: Escritura sin WREN
(Del curso: el controlador envía WRITE sin WREN previo; el modelo de simulación lo ocultaba.)
- TODO
