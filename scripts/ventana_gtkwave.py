#!/usr/bin/env python3
"""Linea de tiempo textual de una transaccion de RAM, para acompanar la captura de GTKWave.
Uso: ventana_gtkwave.py archivo.vcd t_ns
Toma la primera transaccion cuya caida de CS es >= t_ns y muestra los eventos de CS, SCK y MOSI
desde 600 ns antes hasta 4400 ns despues de esa caida."""
import sys
vcd, t0 = sys.argv[1], int(sys.argv[2]) * 1000
want = {"spi_clk_ram": "SCK ", "spi_cs_n_ram": "CS_N", "spi_mosi_ram": "MOSI", "spi_miso_ram": "MISO"}
ids, scope, sel, ev = {}, [], {}, []
with open(vcd) as f:
    for line in f:
        p = line.split()
        if not p: continue
        if p[0] == "$scope": scope.append(p[2])
        elif p[0] == "$upscope": scope.pop()
        elif p[0] == "$var": ids.setdefault(p[3], []).append(".".join(scope + [p[4]]))
        elif p[0] == "$enddefinitions": break
    for nm, etiqueta in want.items():
        c = [(i, n) for i, ns in ids.items() for n in ns if n.endswith("." + nm)]
        if not c: sys.exit("no encuentro " + nm)
        c.sort(key=lambda x: "femto0" not in x[1]); sel[c[0][0]] = etiqueta
    t = 0
    for line in f:
        line = line.strip()
        if not line: continue
        if line[0] == "#": t = int(line[1:])
        elif line[0] in "01xzXZ" and line[1:] in sel: ev.append((t, sel[line[1:]], line[0]))
caida = next((e for e in ev if e[1] == "CS_N" and e[2] == "0" and e[0] >= t0), None)
if caida is None: sys.exit("no hay transaccion despues de t_ns")
T = caida[0]
sub = [e for e in ev if e[1] == "SCK " and e[2] == "1" and e[0] >= T]
print("caida de CS: %d ns | retardo hasta la primera subida de SCK (>= caida): %s ns" % (T // 1000, (sub[0][0] - T) // 1000 if sub else "?"))
print("ventana sugerida para GTKWave: de %d ns a %d ns" % ((T - 600000) // 1000, (T + 4400000) // 1000))
print("%10s  %-4s %s" % ("t rel (ns)", "senal", "valor"))
for tt, nm, v in ev:
    if T - 600000 <= tt <= T + 4400000 and nm != "MISO":
        print("%10d  %-4s %s" % ((tt - T) // 1000, nm, v))
