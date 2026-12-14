# Rebuild the exact historical V1 source without touching main or the V2 delivery.
$ErrorActionPreference = 'Stop'
$root = Split-Path (Split-Path $PSScriptRoot -Parent) -Parent
$ref = '378a09947a344c5405485cb4878f6a25956b2af0'
Push-Location $root
$worktreeAdded = $false
$worktree = $null
try {
    $bl = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
    if ($env:BLENDER_EXE) { $bl = $env:BLENDER_EXE }
    $targetDir = Join-Path $root 'output\kagari_v1_378a099'
    $target = Join-Path $targetDir 'kagari_v1.glb'
    if (Test-Path -LiteralPath $target) { throw "V1 already exists; preserve it before rebuilding: $target" }
    $id = [guid]::NewGuid().ToString('N')
    $out = Join-Path $root "output\kagari_v1_build_$id"
    $worktree = Join-Path $root "output\historical_worktree_$id"
    New-Item -ItemType Directory -Force -Path (Join-Path $root 'output') | Out-Null
    git cat-file -e "$ref^{commit}"
    if ($LASTEXITCODE -ne 0) { throw 'Historical commit missing. Fetch full history from origin first.' }
    git worktree add --detach $worktree $ref
    if ($LASTEXITCODE -ne 0) { throw 'Historical worktree creation failed' }
    $worktreeAdded = $true
    Push-Location $worktree
    try {
        & $bl -b --factory-startup --python-exit-code 1 -P scripts\kagari\kagari_goal_build.py -- --female input\poc01\female\Superhero_Female_FullBody.gltf --ual input\poc01\ual\UAL1_Standard.glb --palette docs\kagari_palette_v1.json --out-dir $out --name kagari_v1
        if ($LASTEXITCODE -ne 0) { throw "Historical V1 build failed: $LASTEXITCODE" }
    } finally { Pop-Location }
    $glb = Join-Path $out 'kagari_v1.glb'
    $report = Join-Path $out 'validate_glb.json'
    python -I scripts\validate_glb.py $glb --embedded-textures --json $report
    if ($LASTEXITCODE -ne 0) { throw 'V1 GLB validation failed' }
    $metrics = Get-Content -Raw -LiteralPath $report | ConvertFrom-Json
    if (!$metrics.valid -or $metrics.triangles -ne 29475 -or $metrics.joints -ne 65 -or $metrics.animations -ne 45 -or $metrics.primitives -ne 25) {
        throw "Historical V1 contract mismatch. Inspect $report; do not promote."
    }
    $original = Join-Path $worktree 'input\poc01\female\Superhero_Female_FullBody.gltf'
    python -I scripts\validate_rig.py $glb --original $original --json (Join-Path $out 'validate_rig.json')
    if ($LASTEXITCODE -ne 0) { throw 'V1 rig validation failed' }
    New-Item -ItemType Directory -Force -Path $targetDir | Out-Null
    Copy-Item -LiteralPath $glb -Destination $target -ErrorAction Stop
    $sha = (Get-FileHash -Algorithm SHA256 -LiteralPath $target).Hash.ToLowerInvariant()
    $receipt = @{source_commit=$ref; sha256=$sha; triangles=29475; joints=65; animations=45; primitives=25}
    [System.IO.File]::WriteAllText((Join-Path $targetDir 'kagari_v1.provenance.json'), ($receipt | ConvertTo-Json), [System.Text.UTF8Encoding]::new($false))
    Write-Host "V1 historical rebuild ready: $target"
    Write-Host "SHA256: $sha"
    Write-Host "Editable source and validation: $out"
} finally {
    if ($worktreeAdded) {
        git worktree remove --force $worktree
        if ($LASTEXITCODE -ne 0) { Write-Warning "Could not remove temporary worktree: $worktree" }
    }
    Pop-Location
}
