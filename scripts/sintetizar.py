#!/usr/bin/env python3
"""Sintesis generica con Yosys de los controladores originales del curso y de las variantes propias.
Uso: sintetizar.py   (variable FEMTO para cambiar la ruta de femto_UN)
Guarda un log por archivo en synth/logs/ y un resumen en synth/resumen.md. No usa PDK: solo celdas genericas."""
import os, re, shutil, subprocess, pathlib, sys
yosys = shutil.which("yosys") or sys.exit("no encuentro yosys")
repo = pathlib.Path(__file__).resolve().parent.parent
src = pathlib.Path(os.environ.get("FEMTO", pathlib.Path.home() / "repositorio/femto_UN")) / "src"
archivos = [
    ("flash original (curso)", src / "MappedSPIFlash.v"),
    ("flash exp1", repo / "rtl/MappedSPIFlash_exp1.v"),
    ("flash exp2", repo / "rtl/MappedSPIFlash_exp2.v"),
    ("RAM original (curso)", src / "MappedSPIRAM.v"),
    ("RAM exp1 (ALIGN)", repo / "rtl/MappedSPIRAM_exp1.v"),
    ("RAM exp2 (ALIGN + 32 bits)", repo / "rtl/MappedSPIRAM_exp2.v"),
]
(repo / "synth/logs").mkdir(parents=True, exist_ok=True)
filas, primer = [], True
for nombre, ruta in archivos:
    top = re.search(r"^\s*module\s+(\w+)", ruta.read_text(), re.M).group(1)
    cmd = [yosys, "-p", "read_verilog -sv %s; hierarchy -check -top %s; synth -top %s; check; stat" % (ruta, top, top)]
    r = subprocess.run(cmd, capture_output=True, text=True)
    salida = r.stdout + r.stderr
    log = repo / "synth/logs" / (ruta.stem + ".log")
    log.write_text(salida)
    bloque = salida[salida.rfind("Printing statistics"):] if "Printing statistics" in salida else ""
    celdas = re.findall(r"Number of cells:\s+(\d+)", bloque) or re.findall(r"^\s*(\d+)\s+cells\s*$", bloque, re.M)
    ffs = sum(int(m) for m in re.findall(r"^\s*\$_\w*DFF\w*_\s+(\d+)", bloque, re.M)) if bloque else 0
    avisos = len(re.findall(r"warning", salida, re.I))
    ok = r.returncode == 0
    filas.append((nombre, top, "si" if ok else "NO", celdas[-1] if celdas else "?", ffs if ffs else "?", avisos))
    if primer:
        print("--- ejemplo de bloque de estadisticas (%s) ---\n%s\n" % (nombre, bloque.strip()[:1500])); primer = False
tabla = "| Variante | Modulo | Sintetiza | Celdas | Flip-flops | Avisos |\n|---|---|---|---|---|---|\n" + "\n".join("| %s | `%s` | %s | %s | %s | %s |" % f for f in filas)
print(tabla)
(repo / "synth/resumen.md").write_text("# Sintesis generica con Yosys\n\nComando por archivo: `read_verilog -sv; hierarchy -check; synth; check; stat`. Sin PDK ni flujo de Tiny Tapeout: son celdas logicas genericas, no area ni temporizacion del chip. Logs en `synth/logs/`.\n\n" + tabla + "\n", encoding="utf-8")
