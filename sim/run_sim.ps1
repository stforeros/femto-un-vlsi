# Uso:
#   .\sim\run_sim.ps1 -Top tb_ejemplo -Files rtl\mi_modulo.v,sim\tb_ejemplo.v
#   .\sim\run_sim.ps1 -Top tb_ejemplo -Files rtl\mi_modulo.v,sim\tb_ejemplo.v -Waves
param(
    [Parameter(Mandatory=$true)][string]$Top,
    [Parameter(Mandatory=$true)][string[]]$Files,
    [switch]$Waves
)

$ErrorActionPreference = "Stop"
New-Item -ItemType Directory -Force -Path build | Out-Null

iverilog -g2012 -s $Top -o "build\$Top.vvp" $Files
vvp "build\$Top.vvp" | Tee-Object -FilePath "build\$Top.log"

if ($Waves -and (Test-Path "$Top.vcd")) {
    Move-Item -Force "$Top.vcd" "build\$Top.vcd"
    gtkwave "build\$Top.vcd"
}
