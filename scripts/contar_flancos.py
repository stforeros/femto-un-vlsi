#!/usr/bin/env python3
"""Cuenta los flancos de spi_clk en cada transaccion (spi_cs_n en bajo) de un VCD.
Uso: python3 contar_flancos.py archivo.vcd
"""
import sys
from collections import Counter


def main(path, clk_name="spi_clk", cs_name="spi_cs_n", scope_end="femto0"):
    ids, scope = {}, []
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
                name = t[4]
                full = ".".join(scope + [name])
                if name in (clk_name, cs_name) and full.endswith(scope_end + "." + name):
                    ids[name] = t[3]
            elif t[0] == "$enddefinitions":
                break

        if clk_name not in ids or cs_name not in ids:
            sys.exit("No encontre %s y %s dentro de %s" % (clk_name, cs_name, scope_end))
        clk_id, cs_id = ids[clk_name], ids[cs_name]

        cs = clk = None
        time = 0
        t0 = None
        sube = baja = 0
        fuera = 0
        trans = []
        for line in f:
            line = line.strip()
            if not line:
                continue
            c = line[0]
            if c == "#":
                time = int(line[1:])
                continue
            if c in "01xzXZ" and len(line) > 1:
                val, ident = c, line[1:]
                if ident == cs_id:
                    if val == "0" and cs != "0":
                        t0, sube, baja = time, 0, 0
                    elif val == "1" and cs == "0" and t0 is not None:
                        trans.append((t0, time, sube, baja))
                        t0 = None
                    cs = val
                elif ident == clk_id:
                    if val == "1" and clk != "1":
                        if t0 is not None:
                            sube += 1
                        else:
                            fuera += 1
                    elif val == "0" and clk == "1" and t0 is not None:
                        baja += 1
                    clk = val

    print("Transacciones (CS en bajo):", len(trans))
    print("Flancos de subida de spi_clk por transaccion:", dict(Counter(x[2] for x in trans)))
    print("Flancos de bajada de spi_clk por transaccion:", dict(Counter(x[3] for x in trans)))
    print("Flancos de subida con CS en alto (fuera de transaccion):", fuera)
    print("Primeras transacciones (t_inicio, t_fin, subidas, bajadas):")
    for x in trans[:10]:
        print("  ", x)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
