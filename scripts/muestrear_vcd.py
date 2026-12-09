#!/usr/bin/env python3
"""Muestrea una senal de datos cada vez que otra senal baja de 1 a 0.
Uso: python3 muestrear_vcd.py archivo.vcd sufijo_dato sufijo_evento [N]
Ej.: python3 muestrear_vcd.py sim.vcd femto0.mapped_spi_flash.rdata femto0.mapped_spi_flash.rbusy 12
"""
import sys


def hexa(v):
    return hex(int(v, 2)) if v and set(v) <= {"0", "1"} else v


def main(path, suf_dato, suf_evt, n=12):
    scope, id_dato, id_evt = [], None, None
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
                if full.endswith(suf_dato) and id_dato is None:
                    id_dato = t[3]
                if full.endswith(suf_evt) and id_evt is None:
                    id_evt = t[3]
            elif t[0] == "$enddefinitions":
                break
        if id_dato is None or id_evt is None:
            sys.exit("No encontre las senales pedidas")
        dato = evt = None
        muestras = []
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
            if ident == id_dato:
                dato = val
            if ident == id_evt:
                if evt == "1" and val == "0":
                    muestras.append(dato)
                evt = val
    print("muestras:", len(muestras))
    print([hexa(m) for m in muestras[:n]])


if __name__ == "__main__":
    if len(sys.argv) not in (4, 5):
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2], sys.argv[3], *(int(x) for x in sys.argv[4:]))
