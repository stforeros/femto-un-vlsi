#!/usr/bin/env python3
"""Decodifica la salida serie (8N1) de la UART desde el VCD.
Uso: decodificar_uart.py archivo.vcd
Mide el ancho de bit en el propio VCD (intervalo entre flancos que se repite) y muestrea a mitad de bit."""
import sys, bisect
from collections import Counter
vcd = sys.argv[1]
ids, scope = {}, []
with open(vcd) as f:
    for line in f:
        p = line.split()
        if not p: continue
        if p[0] == "$scope": scope.append(p[2])
        elif p[0] == "$upscope": scope.pop()
        elif p[0] == "$var": ids.setdefault(p[3], []).append(".".join(scope + [p[4]]))
        elif p[0] == "$enddefinitions": break
    cand = [i for i, ns in ids.items() if any(n.endswith(".uart_tx") for n in ns)]
    if not cand: sys.exit("no encuentro uart_tx")
    tid = cand[0]; ts, vs = [], []; t = 0
    for line in f:
        line = line.strip()
        if not line: continue
        if line[0] == "#": t = int(line[1:])
        elif line[0] in "01xzXZ" and line[1:] == tid:
            ts.append(t); vs.append(line[0])
# empezar en el primer 1 (la linea puede arrancar en x)
k = next((i for i, v in enumerate(vs) if v == "1"), None)
if k is None: sys.exit("la linea TX nunca llega a 1")
ts, vs = ts[k:], vs[k:]
ints = Counter(ts[i + 1] - ts[i] for i in range(len(ts) - 1))
rep = sorted(d for d, n in ints.items() if n >= 3)
if not rep: sys.exit("no hay suficientes flancos para medir el ancho de bit")
T = rep[0]
print("ancho de bit medido: %d ns (%.0f baudios) | intervalos mas comunes (ns): %s" % (T // 1000, 1e12 / T, [(d // 1000, n) for d, n in ints.most_common(4)]))
def val(t):
    i = bisect.bisect_right(ts, t) - 1
    return vs[i] if i >= 0 else "1"
texto, errores, i = [], 0, 0
while i < len(ts) - 1:
    if vs[i] == "0":
        t0 = ts[i]
        ok = val(t0 + T // 2) == "0"
        bits = [val(t0 + T * j + T // 2) for j in range(1, 9)]
        stop = val(t0 + T * 9 + T // 2)
        if not ok or stop != "1" or "x" in bits: errores += 1
        b = sum((1 << n) for n, v in enumerate(bits) if v == "1")
        texto.append((t0, b))
        i = bisect.bisect_right(ts, t0 + T * 9) 
        while i < len(ts) and vs[i] != "0": i += 1
    else:
        i += 1
cadena = "".join(chr(b) if 32 <= b < 127 or b in (9, 10, 13) else "\\x%02x" % b for _, b in texto)
print("caracteres: %d | errores de formato: %d" % (len(texto), errores))
if texto: print("primer caracter a los %d ns, ultimo a los %d ns" % (texto[0][0] // 1000, texto[-1][0] // 1000))
print("TEXTO:", repr(cadena))
