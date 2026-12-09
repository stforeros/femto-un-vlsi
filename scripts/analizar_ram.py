#!/usr/bin/env python3
"""Decodifica las transacciones SPI de la RAM desde el VCD.
Uso: analizar_ram.py archivo.vcd [N_filas]
Muestrea MOSI y MISO justo antes de cada flanco de subida de SCK (SPI modo 0)."""
import sys, bisect
from collections import Counter
vcd = sys.argv[1]; N = int(sys.argv[2]) if len(sys.argv) > 2 else 20
T0 = int(sys.argv[3]) if len(sys.argv) > 3 else 0      # ventana opcional en ns
T1 = int(sys.argv[4]) if len(sys.argv) > 4 else -1
T0 = int(sys.argv[3]) if len(sys.argv) > 3 else 0      # ventana opcional en ns
T1 = int(sys.argv[4]) if len(sys.argv) > 4 else -1
want = {"clk": "spi_clk_ram", "cs": "spi_cs_n_ram", "mosi": "spi_mosi_ram", "miso": "spi_miso_ram"}
ids = {}
with open(vcd) as f:
    scope = []
    for line in f:
        p = line.split()
        if not p: continue
        if p[0] == "$scope": scope.append(p[2])
        elif p[0] == "$upscope": scope.pop()
        elif p[0] == "$var": ids.setdefault(p[3], []).append(".".join(scope + [p[4]]))
        elif p[0] == "$enddefinitions": break
    sel = {}
    for k, nm in want.items():
        c = [(i, n) for i, ns in ids.items() for n in ns if n.endswith("." + nm)]
        if not c: sys.exit("no encuentro la senal " + nm)
        c.sort(key=lambda x: "femto0" not in x[1])
        sel[c[0][0]] = k
    ser = {k: ([], []) for k in want}; t = 0
    for line in f:
        line = line.strip()
        if not line: continue
        if line[0] == "#": t = int(line[1:])
        elif line[0] in "01xzXZ" and line[1:] in sel:
            k = sel[line[1:]]; ser[k][0].append(t); ser[k][1].append(line[0])
def antes(k, t):
    i = bisect.bisect_left(ser[k][0], t) - 1
    return ser[k][1][i] if i >= 0 else "x"
def hx(b):
    return "x" if (not b or "x" in b or "z" in b) else "0x%x" % int(b, 2)
cst, csv = ser["cs"]
subidas = [tt for tt, v in zip(*ser["clk"]) if v == "1"]
trans = []
for i, (tt, v) in enumerate(zip(cst, csv)):
    if v != "0": continue
    fin = next((cst[j] for j in range(i + 1, len(cst)) if csv[j] == "1"), None)
    if fin is None: continue
    ed = [e for e in subidas if tt < e < fin]
    mo = "".join(antes("mosi", e) for e in ed); mi = "".join(antes("miso", e) for e in ed)
    trans.append((tt, len(ed), mo, mi))
print("transacciones RAM:", len(trans))
print("%-4s %-10s %-5s %-6s %-9s %s" % ("#", "t_ns", "SCK", "cmd", "addr", "datos"))
cmds = Counter(); nes = Counter(); sin_wren = 0; bits_lect = Counter(); bits_esc = Counter(); prev = None
for n, (tt, ne, mo, mi) in enumerate(trans):
    cmd = hx(mo[:8]); cmds[cmd] += 1; nes[ne] += 1
    addr = hx(mo[8:32]) if ne > 8 else "-"
    if cmd == "0x3": dat = "MISO " + hx(mi[32:]) + " (%d bits)" % len(mi[32:]); bits_lect[len(mi[32:])] += 1
    elif cmd == "0x2":
        dat = "MOSI " + hx(mo[32:]) + " (%d bits)" % len(mo[32:]); bits_esc[len(mo[32:])] += 1
        if prev != "0x6": sin_wren += 1
    else: dat = ""
    if n < N or T0 <= tt // 1000 <= T1: print("%-4d %-10d %-5d %-6s %-9s %s" % (n, tt // 1000, ne, cmd, addr, dat))
    prev = cmd
print("comandos:", dict(cmds)); print("transacciones por numero de flancos SCK:", dict(sorted(nes.items())))
print("lecturas (0x3): bits de datos por lectura en el cable:", dict(bits_lect))
print("escrituras (0x2): bits de datos:", dict(bits_esc), "| sin 0x6 inmediatamente antes:", sin_wren)

# --- relacion entre transacciones corridas (flanco perdido) y la posicion de SCK respecto a CS ---
def d0(tt):
    i = bisect.bisect_left(subidas, tt)
    return subidas[i] - tt if i < len(subidas) else None
def dprev(tt):
    i = bisect.bisect_right(subidas, tt) - 1
    return tt - subidas[i] if i >= 0 else None
g = {"corridas": (Counter(), Counter()), "normales": (Counter(), Counter())}
for tt, ne, mo, mi in trans:
    k = "corridas" if hx(mo[:8]) in ("0x4", "0x6") else "normales"
    g[k][0][d0(tt)] += 1; g[k][1][dprev(tt)] += 1
for k, (a, b) in g.items():
    print("%s (%d): retardo CS baja -> subida >= (ps) %s" % (k, sum(a.values()), a.most_common(6)))
    print("%s: tiempo desde la subida anterior hasta CS baja (ps) %s" % (k, b.most_common(6)))
