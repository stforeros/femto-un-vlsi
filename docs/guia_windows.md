# Guía para Windows

## Opción A (recomendada): OSS CAD Suite
Un solo paquete con Icarus Verilog, Yosys y GTKWave.

1. Descarga la versión para Windows desde https://github.com/YosysHQ/oss-cad-suite-build/releases (archivo `oss-cad-suite-windows-x64-...`).
2. Ejecuta el instalador o descomprime en una carpeta sin espacios, por ejemplo `C:\oss-cad-suite`.
3. Cada vez que abras PowerShell, activa el entorno:
   ```powershell
   C:\oss-cad-suite\environment.ps1
   ```
4. Comprueba:
   ```powershell
   iverilog -V
   yosys -V
   gtkwave --version
   ```

## Opción B: WSL (Ubuntu dentro de Windows)
```powershell
wsl --install
```
Reinicia, abre Ubuntu y ejecuta:
```bash
sudo apt update
sudo apt install iverilog yosys gtkwave make
```
Los scripts `.ps1` son para la opción A; en WSL usa los comandos de `sim/README.md`.

## Git y GitHub
1. Instala Git: https://git-scm.com/download/win
2. Crea la cuenta en https://github.com y un repo nuevo vacío.
3. En PowerShell, dentro de la carpeta del proyecto:
   ```powershell
   git init
   git add .
   git commit -m "Estructura inicial"
   git branch -M main
   git remote add origin https://github.com/TU_USUARIO/femto-un-vlsi.git
   git push -u origin main
   ```
   Al hacer `push`, Windows abrirá una ventana para iniciar sesión en GitHub.

Más simple aún: en la web del repo usa **Add file > Upload files** y arrastra las carpetas.
