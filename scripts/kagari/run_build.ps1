# Build + render quick review. Usage: .\scripts\kagari\run_build.ps1 -Views front,threeq -Prefix r2
param([string]$Views = "front,threeq,face,back", [string]$Prefix = "r", [switch]$Export)
$ErrorActionPreference = 'Continue'
$Views = ($Views -replace '\s+', ',')  # PowerShell turns a,b into 'a b' for [string] params
$root = Split-Path (Split-Path $PSScriptRoot -Parent) -Parent
Set-Location $root
$bl = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
if ($env:BLENDER_EXE) { $bl = $env:BLENDER_EXE }
$extra = @(); if (-not $Export) { $extra += '--no-export' }
& $bl -b --factory-startup -P scripts\kagari\kagari_goal_build.py -- --female input\poc01\female\Superhero_Female_FullBody.gltf --ual input\poc01\ual\UAL1_Standard.glb --out-dir output\kagari_goal_v1 --name kagari_goal_v1 @extra 2>&1 | Select-String 'KAGARI_BUILD'
& $bl -b --factory-startup -P scripts\kagari\kagari_goal_render.py -- --blend output\kagari_goal_v1\kagari_goal_v1.blend --out-dir output\kagari_goal_v1\review --prefix $Prefix --views $Views 2>&1 | Select-String 'RENDERED|Traceback|RuntimeError'
