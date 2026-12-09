# Resultados

## Controlador de la flash SPI: variantes (simulación RTL, 18,9 ms, testbench del curso)

| Variante | Lecturas | Palabras entregadas | Flancos por lectura | Coincidencias con cambios de CS | SCK con CS en alto |
|---|---|---|---|---|---|
| `705a9c8` (antigua, 2025-10-22) | 1967 | correctas | 65 de bajada (incluye 1 coincidente con CS al bajar en 473) | subida de SCK al subir CS en todas; 244 con retardo CS→SCK de 0 ns | 28374 |
| `b28ff83` (corregida del curso, 2026-09-28) | 2426 | **desplazadas un bit** | 64 / 64 | ninguna | 33 |
| `exp1` (propia) | 1206 | 11 de 12 correctas (la 2.ª dio `0x4`) | 64 / 64 dentro | subida de SCK al subir CS en todas; 73 bajadas al bajar CS | 0 |
| `exp2` (propia) | 1318 | correctas (12 primeras); **reinicia cada 131 palabras** | 64 / 64 | ninguna | 0 |
| `combo1` = `exp2` + RAM `ALIGN` (propia) | 1979 | correctas; misma secuencia que la antigua al colapsar bucles de espera | 64 / 64 | ninguna | 0 |

Reproducir: `./scripts/comparar_versiones.sh` y `./scripts/simular_variante.sh rtl/MappedSPIFlash_exp2.v exp2`.
Salida de las corridas del curso: `docs/comparacion_versiones_flash.txt`.

## RAM: transacciones corridas (flanco perdido), antes y despues de `ALIGN`

| Variante | Transacciones | Corridas | Retardo CS->primera subida de SCK |
|---|---|---|---|
| flash antigua + RAM original | 116 | 7 | 40-240 ns normales; 0 y 320-400 ns las corridas |
| `exp2` + RAM original | 302 | 70 | 120-240 ns normales; 0 y 280-320 ns las corridas |
| `exp2` + RAM `ALIGN` (`combo1`) | 116 | **0** | 160 ns en todas |

Reproducir: `./scripts/simular_combo.sh rtl/MappedSPIFlash_exp2.v rtl/MappedSPIRAM_exp1.v combo1` y `python3 scripts/comparar_secuencias.py /tmp/versiones/palabras_705a9c8.txt /tmp/versiones/palabras_combo1.txt`.

## Hallazgo: exp2 no ejecuta el programa completo
Comparando la secuencia de palabras con `705a9c8`, coincide hasta la 131; en la 132 (justo después de un `ret`) exp2 entrega las instrucciones de arranque (`0x10137`...). Se repite cada 131 palabras (22 apariciones de `0x10137` contra 2 en la antigua). Causa medida: lectura de RAM con un flanco de SCK perdido (comando y dirección desplazados un bit) que entrega `0x7fffffff`; ver docs/bugs.md.

## Pendiente
- Bug 2 (31 bits en lectura de RAM): medir con una lectura cuyo bit 31 sea 1.
- Bit de más en las escrituras de RAM (65 flancos).
- Comparar también datos de RAM y salida de la UART entre versiones.
- Bugs 2 y 3 (RAM): medir con el mismo método.
- Síntesis con Yosys: TODO.
- Capturas de GTKWave en `docs/img/`: TODO.
