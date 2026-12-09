#!/usr/bin/env python3
"""Linea de tiempo de varias senales alrededor de la N-esima bajada de otra.
Uso: linea_tiempo.py archivo.vcd suf_evento N ventana_antes_ps ventana_despues_ps suf1 suf2 ...
Imprime una fila (valores actuales de todas las senales) cada vez que alguna cambia."""
import sys
vcd, suf_ev, N, antes, despues, *sufs = sys.argv[1:]
N = int(N); antes = int(antes); despues = int(despues)
ids = {}      # id -> [nombres completos]
scope = []
with open(vcd) as f:
    for line in f:
        p = line.split()
        if not p: continue
        if p[0] == "$scope": scope.append(p[2])
        elif p[0] == "$upscope": scope.pop()
        elif p[0] == "$var":
            full = ".".join(scope + [p[4]])
            ids.setdefault(p[3], []).append(full)
        elif p[0] == "$enddefinitions": break
    ev_ids = [i for i, ns in ids.items() if any(n.endswith(suf_ev) for n in ns)]
    cols = []   # (id, nombre)
    for s in sufs:
        for i, ns in ids.items():
            for n in ns:
                if n.endswith(s): cols.append((i, n))
    print("# columnas:", [n for _, n in cols], file=sys.stderr)
    # primera pasada: instante de la N-esima bajada
    t = 0; prev = None; falls = 0; tN = None; cur = {}
    rows = []
    for line in f:
        line = line.strip()
        if not line: continue
        if line[0] == "#":
            t = int(line[1:]); continue
        if line[0] == "b":
            v, i = line[1:].split(); 
            try: v = hex(int(v, 2))
            except ValueError: v = "x"
        elif line[0] in "01xzXZ": v, i = line[0], line[1:]
        else: continue
        if i in ev_ids:
            if prev == "1" and v == "0":
                falls += 1
                if falls == N: tN = t
            prev = v
        cur_changed = any(i == c for c, _ in cols)
        if cur_changed:
            cur[i] = v
            rows.append((t, tuple(cur.get(c, "?") for c, _ in cols)))
        if tN is not None and t > tN + despues: break
if tN is None: sys.exit("no se encontro la bajada N")
print("# instante de la bajada %d: %d ps" % (N, tN))
last = None
for t, vals in rows:
    if tN - antes <= t <= tN + despues and vals != last:
        print(t, *vals); last = vals
