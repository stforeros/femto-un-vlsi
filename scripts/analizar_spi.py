#!/usr/bin/env python3
"""Analiza spi_clk respecto a spi_cs_n en un VCD, separando los flancos que
coinciden en el tiempo con los cambios de CS.
Uso: python3 analizar_spi.py archivo.vcd [nombre_clk nombre_cs]
(por defecto spi_clk y spi_cs_n; para la RAM: spi_clk_ram spi_cs_n_ram)
"""
import sys
from bisect import bisect_left, bisect_right
from collections import Counter


def leer(path, scope_end="femto0", clk_name="spi_clk", cs_name="spi_cs_n"):
    ids, scope = {}, []
    cs_ev, clk_r, clk_f = [], [], []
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
            sys.exit("No encontre %s y %s en %s" % (clk_name, cs_name, scope_end))
        clk_id, cs_id = ids[clk_name], ids[cs_name]
        time, cs, clk = 0, None, None
        for line in f:
            line = line.strip()
            if not line:
                continue
            c = line[0]
            if c == "#":
                time = int(line[1:])
                continue
            if c in "01xzXZ" and len(line) > 1:
                ident = line[1:]
                if ident == cs_id:
                    if c != cs:
                        cs_ev.append((time, c))
                        cs = c
                elif ident == clk_id:
                    if c == "1" and clk != "1":
                        clk_r.append(time)
                    elif c == "0" and clk == "1":
                        clk_f.append(time)
                    clk = c
    return cs_ev, clk_r, clk_f


def dentro(lista, a, b):
    return bisect_left(lista, b) - bisect_right(lista, a)


def igual(lista, t):
    return bisect_right(lista, t) - bisect_left(lista, t)


def main(path, clk_name="spi_clk", cs_name="spi_cs_n"):
    cs_ev, clk_r, clk_f = leer(path, clk_name=clk_name, cs_name=cs_name)
    trans, tf = [], None
    for t, v in cs_ev:
        if v == "0":
            tf = t
        elif v == "1" and tf is not None:
            trans.append((tf, t))
            tf = None

    nombres = ["subidas dentro", "subidas = CS baja", "subidas = CS sube",
               "bajadas dentro", "bajadas = CS baja", "bajadas = CS sube"]
    h = {n: Counter() for n in nombres}
    retardo = Counter()
    usados_r = 0
    for tf, tr in trans:
        vals = [dentro(clk_r, tf, tr), igual(clk_r, tf), igual(clk_r, tr),
                dentro(clk_f, tf, tr), igual(clk_f, tf), igual(clk_f, tr)]
        for n, v in zip(nombres, vals):
            h[n][v] += 1
        usados_r += vals[0] + vals[1] + vals[2]
        i = bisect_left(clk_r, tf)
        if i < len(clk_r) and clk_r[i] <= tr:
            retardo[clk_r[i] - tf] += 1

    print("Transacciones:", len(trans))
    for n in nombres:
        print("%-20s %s" % (n, dict(sorted(h[n].items()))))
    print("Subidas con CS en alto:", len(clk_r) - usados_r)
    print("Retardo CS baja -> 1a subida de SCK (ps), mas frecuentes:", retardo.most_common(5))


if __name__ == "__main__":
    if len(sys.argv) not in (2, 4):
        sys.exit(__doc__)
    main(*sys.argv[1:])
