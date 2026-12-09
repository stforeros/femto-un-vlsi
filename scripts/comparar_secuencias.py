#!/usr/bin/env python3
"""Compara dos secuencias de palabras de la flash ignorando cuantas vueltas da cada bucle.
Uso: comparar_secuencias.py palabras_A.txt palabras_B.txt
Colapsa repeticiones consecutivas de bloques de 1 a 6 palabras (bucles de espera) y compara."""
import sys
def quitar_x_final(w):
    # la simulacion puede cortarse a media lectura y dejar una palabra con x al final
    while w and (w[-1] == "x" or "x" in w[-1][2:]):
        w = w[:-1]
    return w
def colapsar(w):
    cambio = True
    while cambio:
        cambio = False
        for k in range(1, 7):
            out, i = [], 0
            while i < len(w):
                if i + 2 * k <= len(w) and w[i:i + k] == w[i + k:i + 2 * k]:
                    j = i + k
                    while j + k <= len(w) and w[j:j + k] == w[i:i + k]:
                        j += k
                    out.extend(w[i:i + k]); i = j; cambio = True
                else:
                    out.append(w[i]); i += 1
            w = out
    return w
a, b = [colapsar(quitar_x_final([l.strip() for l in open(f) if l.strip()])) for f in sys.argv[1:3]]
print("longitud tras colapsar bucles: A=%d B=%d" % (len(a), len(b)))
n = min(len(a), len(b))
for i in range(n):
    if a[i] != b[i]:
        print("PRIMERA DIFERENCIA en la posicion %d" % i)
        print("  A:", a[max(0, i - 3):i + 4]); print("  B:", b[max(0, i - 3):i + 4]); break
else:
    print("IGUALES en las %d posiciones comunes" % n)
