#!/usr/bin/env python3
"""Compara el dato de lectura que viaja por MISO (RAM) con el rdata que entrega el controlador.
Uso: comparar_rdata.py archivo.vcd"""
import sys, bisect
from collections import Counter
vcd = sys.argv[1]
nombres = {"clk": "spi_clk_ram", "cs": "spi_cs_n_ram", "mosi": "spi_mosi_ram", "miso": "spi_miso_ram", "rdata": "mapped_spi_ram.rdata"}
ids, scope, sel = {}, [], {}
with open(vcd) as f:
    for line in f:
        p = line.split()
        if not p: continue
        if p[0] == "$scope": scope.append(p[2])
        elif p[0] == "$upscope": scope.pop()
        elif p[0] == "$var": ids.setdefault(p[3], []).append(".".join(scope + [p[4]]))
        elif p[0] == "$enddefinitions": break
    for k, nm in nombres.items():
        c = [(i, n) for i, ns in ids.items() for n in ns if n.endswith("." + nm)]
        if not c: sys.exit("no encuentro " + nm)
        c.sort(key=lambda x: "femto0" not in x[1]); sel[c[0][0]] = k
    ser = {k: ([], []) for k in nombres}; t = 0
    for line in f:
        line = line.strip()
        if not line: continue
        c0 = line[0]
        if c0 == "#": t = int(line[1:])
        elif c0 == "b":
            v, i = line[1:].split()
            if sel.get(i) == "rdata":
                ser["rdata"][0].append(t); ser["rdata"][1].append(int(v, 2) if set(v) <= {"0", "1"} else None)
        elif c0 in "01xzXZ" and line[1:] in sel:
            k = sel[line[1:]]; ser[k][0].append(t); ser[k][1].append(c0)
def antes(k, t):
    i = bisect.bisect_left(ser[k][0], t) - 1
    return ser[k][1][i] if i >= 0 else "x"
def valor(k, t):
    i = bisect.bisect_right(ser[k][0], t) - 1
    return ser[k][1][i] if i >= 0 else None
def entero(b):
    return int(b, 2) if b and set(b) <= {"0", "1"} else None
cst, csv = ser["cs"]
subidas = [tt for tt, v in zip(*ser["clk"]) if v == "1"]
grupos = {"normales (cmd 0x3, 64 flancos)": [], "corridas (cmd 0x6, 63 flancos)": []}
for i, (tt, v) in enumerate(zip(cst, csv)):
    if v != "0": continue
    fin = next((cst[j] for j in range(i + 1, len(cst)) if csv[j] == "1"), None)
    if fin is None: continue
    ed = [e for e in subidas if tt < e < fin]
    mo = "".join(antes("mosi", e) for e in ed); mi = "".join(antes("miso", e) for e in ed)
    cmd = entero(mo[:8])
    if cmd == 3 and len(ed) == 64: g = "normales (cmd 0x3, 64 flancos)"
    elif cmd == 6 and len(ed) == 63: g = "corridas (cmd 0x6, 63 flancos)"
    else: continue
    grupos[g].append((entero(mi[-32:]), valor("rdata", fin), valor("rdata", tt)))
for g, lst in grupos.items():
    cl, pares = Counter(), Counter(); tot_p = [0, 0]
    for w, r, prev in lst:
        if w is None or r is None: c = "con x"
        elif w == r: c = "igual"
        elif r == (w & 0x7fffffff): c = "bit 31 perdido (rdata = cable sin bit 31)"
        elif r == (w >> 1): c = "ultimo bit perdido (rdata = cable >> 1)"
        else: c = "otro"
        if w is not None and r is not None and prev is not None:
            tot_p[0] += 1; tot_p[1] += (r == ((w & 0x7fffffff) | ((prev & 1) << 31)))
        cl[c] += 1; pares[(w, r, c)] += 1
    msb1 = sum(1 for w, r, _ in lst if w is not None and w >> 31)
    print("\n== %s: %d lecturas | con bit 31 = 1 en el cable: %d" % (g, len(lst), msb1))
    print("   rdata = (cable sin bit 31) con bit 31 = bit 0 del rdata anterior: coincide en %d de %d" % (tot_p[1], tot_p[0]))
    for c, n in cl.most_common(): print("   %-45s %d" % (c, n))
    print("   cable        rdata        clase                       veces")
    for (w, r, c), n in sorted(pares.items(), key=lambda x: (-(x[0][0] or 0) >> 31, -x[1]))[:12]:
        print("   %-12s %-12s %-27s %d" % (hex(w) if w is not None else "x", hex(r) if r is not None else "x", c[:27], n))
