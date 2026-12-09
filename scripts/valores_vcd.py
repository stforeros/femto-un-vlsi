#!/usr/bin/env python3
"""Resume los valores de una senal de un VCD.
Uso: python3 valores_vcd.py archivo.vcd sufijo_jerarquico   (p. ej. femto0.CPU.PC)
"""
import sys


def fmt(v):
    return hex(int(v, 2)) if v and set(v) <= {"0", "1"} else v


def main(path, sufijo, max_distintos=12):
    scope, ids = [], {}
    with open(path) as f:
        for line in f:
            t = line.split()
            if not t:
                continue
            if t[0] == "$scope":
                scope.append(t[2])
            elif t[0] == "$upscope":
                scope.pop()
            elif t[0] == "$var":
                full = ".".join(scope + [t[4]])
                if full.endswith(sufijo):
                    ids.setdefault(t[3], full)
            elif t[0] == "$enddefinitions":
                break
        if not ids:
            sys.exit("No encontre ninguna senal que termine en " + sufijo)
        cambios = {i: 0 for i in ids}
        orden = {i: [] for i in ids}
        vistos = {i: set() for i in ids}
        ult = {}
        for line in f:
            line = line.strip()
            if not line:
                continue
            c = line[0]
            if c in "bB" and " " in line:
                val, ident = line[1:].split()
            elif c in "01xzXZ" and len(line) > 1:
                val, ident = c, line[1:]
            else:
                continue
            if ident in ids:
                cambios[ident] += 1
                ult[ident] = val
                if val not in vistos[ident]:
                    vistos[ident].add(val)
                    orden[ident].append(val)
    for i, full in ids.items():
        print(full)
        print("  cambios:", cambios[i], "| valores distintos:", len(orden[i]))
        print("  primeros distintos:", [fmt(v) for v in orden[i][:max_distintos]])
        print("  ultimo valor:", fmt(ult.get(i)))


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
