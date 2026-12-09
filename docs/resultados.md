# Resultados

## Controlador de la flash SPI: variantes (simulación RTL, 18,9 ms, testbench del curso)

| Variante | Lecturas | Palabras entregadas | Flancos por lectura | Coincidencias con cambios de CS | SCK con CS en alto |
|---|---|---|---|---|---|
| `705a9c8` (antigua, 2025-10-22) | 1967 | correctas | 65 de bajada (incluye 1 coincidente con CS al bajar en 473) | subida de SCK al subir CS en todas; 244 con retardo CS→SCK de 0 ns | 28374 |
| `b28ff83` (corregida del curso, 2026-09-28) | 2426 | **desplazadas un bit** | 64 / 64 | ninguna | 33 |
| `exp1` (propia) | 1206 | 11 de 12 correctas (la 2.ª dio `0x4`) | 64 / 64 dentro | subida de SCK al subir CS en todas; 73 bajadas al bajar CS | 0 |
| `exp2` (propia) | 1318 | correctas (12 primeras) | 64 / 64 | ninguna | 0 |

Reproducir: `./scripts/comparar_versiones.sh` y `./scripts/simular_variante.sh rtl/MappedSPIFlash_exp2.v exp2`.
Salida de las corridas del curso: `docs/comparacion_versiones_flash.txt`.

## Pendiente
- Bugs 2 y 3 (RAM): medir con el mismo método.
- Síntesis con Yosys: TODO.
- Capturas de GTKWave en `docs/img/`: TODO.
