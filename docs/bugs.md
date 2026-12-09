# Bugs del chip fabricado y correcciones

Los tres bugs están documentados originalmente en el repositorio del curso (cicamargoba/VLSI, sección 10). Aquí va lo que **yo** observé y corregí. Escribe con tus palabras y adjunta tus capturas.

## Plantilla (copia una por bug)

### Bug N: nombre corto
- **Módulo afectado:** TODO (archivo y nombre del módulo)
- **Síntoma:** TODO (qué se ve mal)
- **Cómo lo detecté:** TODO (qué testbench, qué señales en GTKWave)
- **Captura:** `docs/img/bugN_antes.png`
- **Causa:** TODO
- **Corrección en Verilog:** TODO (qué línea o lógica cambié; pega el fragmento)
- **Verificación:** TODO (qué prueba pasa ahora) · `docs/img/bugN_despues.png`
- **Hecho por mí / en equipo:** TODO

---

## Bug 1: Flash con 65 flancos de SCK y skew CS/SCK
(Descripción del curso: la flash se lee con un flanco de más y, cuando CS baja junto con SCK, el comando se corre un bit.)
- TODO: tu observación y tu corrección

## Bug 2: RAM captura 31 bits
(Descripción del curso: el controlador termina antes y el bit 31 queda con el valor anterior.)
- TODO

## Bug 3: Escritura sin WREN
(Descripción del curso: el controlador envía WRITE sin WREN previo; el modelo de simulación lo ocultaba.)
- TODO
