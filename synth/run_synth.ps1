# Uso: .\synth\run_synth.ps1 -Top mi_modulo
# Edita synth\sintesis.ys con tus archivos y el módulo superior.
param([string]$Top = "mi_modulo")

$ErrorActionPreference = "Stop"
New-Item -ItemType Directory -Force -Path build | Out-Null
yosys -l synth\yosys.log -s synth\sintesis.ys
Write-Host "Log guardado en synth\yosys.log"
