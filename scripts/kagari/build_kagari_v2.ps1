# Build frozen Kagari V2 in an isolated local directory; never overwrite an existing delivery.
$ErrorActionPreference = 'Stop'
$root = Split-Path (Split-Path $PSScriptRoot -Parent) -Parent
Push-Location $root
try {
    $bl = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
    if ($env:BLENDER_EXE) { $bl = $env:BLENDER_EXE }
    $target = Join-Path $root 'output\kagari_v2\kagari_v2.glb'
    if (Test-Path -LiteralPath $target) { throw "Preserve or move the existing GLB before rebuilding: $target" }
    $out = Join-Path $root ('output\kagari_v2_build_' + [guid]::NewGuid().ToString('N'))
    $female = 'input\poc01\female\Superhero_Female_FullBody.gltf'
    & $bl -b --factory-startup --python-exit-code 1 -P scripts\kagari\kagari_goal_build.py -- --female $female --ual input\poc01\ual\UAL1_Standard.glb --out-dir $out --name kagari_v2
    if ($LASTEXITCODE -ne 0) { throw "V2 build failed: $LASTEXITCODE" }
    $glb = Join-Path $out 'kagari_v2.glb'
    $report = Join-Path $out 'validate_glb.json'
    python -I scripts\validate_glb.py $glb --embedded-textures --json $report
    if ($LASTEXITCODE -ne 0) { throw 'GLB validation failed' }
    $metrics = Get-Content -Raw -LiteralPath $report | ConvertFrom-Json
    if (!$metrics.valid -or $metrics.triangles -ne 39643 -or $metrics.joints -ne 65 -or $metrics.animations -ne 45 -or $metrics.primitives -ne 41) {
        throw "Not frozen V2 topology/rig contract. Inspect $report; do not promote."
    }
    python -I scripts\validate_rig.py $glb --original $female --json (Join-Path $out 'validate_rig.json')
    if ($LASTEXITCODE -ne 0) { throw 'Rig validation failed' }
    New-Item -ItemType Directory -Path (Split-Path $target -Parent) -Force | Out-Null
    Copy-Item -LiteralPath $glb -Destination $target -ErrorAction Stop
    Get-FileHash -Algorithm SHA256 -LiteralPath $target
    Write-Host "V2 candidate ready for viewer: $target"
    Write-Host "Editable Blender source and validation reports: $out"
} finally {
    Pop-Location
}
