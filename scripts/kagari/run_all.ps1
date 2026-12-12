# Full run: build + export GLB, render the 9 deliverable views for the new model and the POC-01 "before".
$ErrorActionPreference = 'Continue'
$root = Split-Path (Split-Path $PSScriptRoot -Parent) -Parent
Set-Location $root
$bl = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
if ($env:BLENDER_EXE) { $bl = $env:BLENDER_EXE }
$sw = [Diagnostics.Stopwatch]::StartNew()
& $bl -b --factory-startup -P scripts\kagari\kagari_goal_build.py -- --female input\poc01\female\Superhero_Female_FullBody.gltf --ual input\poc01\ual\UAL1_Standard.glb --out-dir output\kagari_goal_v1 --name kagari_goal_v1 2>&1 | Select-String 'KAGARI_BUILD'
"build+export: $([math]::Round($sw.Elapsed.TotalSeconds,1))s"
& $bl -b --factory-startup -P scripts\kagari\kagari_goal_render.py -- --blend output\kagari_goal_v1\kagari_goal_v1.blend --out-dir output\kagari_goal_v1 --prefix kagari_goal_v1 2>&1 | Select-String 'RENDERED|RuntimeError'
if (Test-Path output\poc01\kagari_poc01.blend) {
  & $bl -b --factory-startup -P scripts\kagari\kagari_goal_render.py -- --blend output\poc01\kagari_poc01.blend --out-dir output\kagari_goal_v1\before --prefix before 2>&1 | Select-String 'RENDERED|RuntimeError'
} else { Write-Warning "output\poc01\kagari_poc01.blend missing: run scripts\poc01_costume.py first (see AGENTS.md)" }
