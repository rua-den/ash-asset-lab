# End-to-end: Blender pipeline + independent GLB validation. Wall-clock timed.
# Usage: .\scripts\run_pipeline.ps1 -Source input\Skeleton_Rogue.glb -Name kagari_test
param(
    [Parameter(Mandatory)][string]$Source,
    [Parameter(Mandatory)][string]$Name,
    [int]$Resolution = 1024
)
$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot -Parent
$envJson = & "$PSScriptRoot\detect_env.ps1" | ConvertFrom-Json
if (-not $envJson.blender) { throw "Blender not found. Install the official build (winget install BlenderFoundation.Blender) or set BLENDER_EXE." }
$out = Join-Path $root "output\$Name"
New-Item -ItemType Directory -Force $out | Out-Null

$sw = [Diagnostics.Stopwatch]::StartNew()
# Blender writes warnings to stderr; under Windows PowerShell 5.1 + 'Stop' that would abort the script.
$ErrorActionPreference = 'Continue'
& $envJson.blender -b --factory-startup -P "$PSScriptRoot\blender_pipeline.py" -- `
    --input (Resolve-Path $Source) --out-dir $out --name $Name --resolution $Resolution 2>&1 |
    Tee-Object "$out\blender.log" | Select-String 'PIPELINE_RESULT|Error|Traceback'
$blExit = $LASTEXITCODE
$ErrorActionPreference = 'Stop'
$sw.Stop()
"Blender exit=$blExit wall=$([math]::Round($sw.Elapsed.TotalSeconds,2))s"

python -I "$PSScriptRoot\validate_glb.py" "$out\$Name.glb" --json "$out\${Name}_validation.json" | Out-Null
$valExit = $LASTEXITCODE
"Validator exit=$valExit (see $out\${Name}_validation.json)"
if ($blExit -ne 0 -or $valExit -ne 0) { exit 1 }
