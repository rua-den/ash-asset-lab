# Build, render and validate Kagari. Never accept stale outputs.
$ErrorActionPreference = 'Stop'
$root = Split-Path (Split-Path $PSScriptRoot -Parent) -Parent
Push-Location $root
try {
  $bl = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
  if ($env:BLENDER_EXE) { $bl = $env:BLENDER_EXE }
  $out = 'output\kagari_goal_v1'
  $name = 'kagari_goal_v1'
  $denseClips = 'Roll,Roll_RM,Crouch_Fwd_Loop,Crouch_Idle_Loop,Sitting_Enter,Sitting_Exit,Sitting_Idle_Loop,Jog_Fwd_Loop,Sprint_Loop,Sword_Attack,Swim_Fwd_Loop'
  $views = @('front','side','back','threeq','face','detail','iso','sword','roll')
  function Invoke-Checked([string]$exe, [string[]]$arguments) {
    & $exe @arguments
    if ($LASTEXITCODE -ne 0) { throw "$exe failed: $LASTEXITCODE" }
  }
  function Assert-Output([string]$path) {
    if (!(Test-Path -LiteralPath $path -PathType Leaf) -or (Get-Item -LiteralPath $path).Length -eq 0) { throw "Missing or empty output: $path" }
  }
  $files = @("$out\validate_glb.json","$out\$name.blend","$out\$name.glb","$out\${name}_audit.json","$out\${name}_before_after.png","$out\${name}_build_metrics.json","$out\${name}_rig.json","$out\${name}_quality_gate.json")
  $files += @($views | ForEach-Object { "$out\${name}_$_.png" })
  foreach ($file in $files) { if (Test-Path -LiteralPath $file) { Remove-Item -LiteralPath $file -Force } }
  Invoke-Checked $bl @('-b','--factory-startup','--python-exit-code','1','-P','scripts\kagari\kagari_goal_build.py','--','--female','input\poc01\female\Superhero_Female_FullBody.gltf','--ual','input\poc01\ual\UAL1_Standard.glb','--out-dir',$out,'--name',$name)
  Assert-Output "$out\$name.blend"
  Assert-Output "$out\$name.glb"
  Invoke-Checked 'python' @('-I','scripts\validate_glb.py',"$out\$name.glb",'--embedded-textures','--json',"$out\validate_glb.json")
  Invoke-Checked 'python' @('-I','scripts\validate_rig.py',"$out\$name.glb",'--original','input\poc01\female\Superhero_Female_FullBody.gltf','--json',"$out\${name}_rig.json")
  Invoke-Checked $bl @('-b','--factory-startup','--python-exit-code','1','-P','scripts\kagari\kagari_goal_render.py','--','--blend',"$out\$name.blend",'--out-dir',$out,'--prefix',$name)
  foreach ($view in $views) { Assert-Output "$out\${name}_$view.png" }
  $audit = @('-b','--factory-startup','--python-exit-code','1','-P','scripts\kagari\kagari_goal_audit.py','--','--blend',"$out\$name.blend",'--out-dir',$out,'--dense-clips',$denseClips)
  if (Test-Path 'output\poc01\kagari_poc01.blend') {
    foreach ($view in $views) { $file = "$out\before\before_$view.png"; if (Test-Path -LiteralPath $file) { Remove-Item -LiteralPath $file -Force } }
    Invoke-Checked $bl @('-b','--factory-startup','--python-exit-code','1','-P','scripts\kagari\kagari_goal_render.py','--','--blend','output\poc01\kagari_poc01.blend','--out-dir',"$out\before",'--prefix','before')
    foreach ($view in $views) { Assert-Output "$out\before\before_$view.png" }
    $audit += @('--before-dir',"$out\before")
  } else { Write-Warning 'POC-01 baseline absent; no before/after comparison.' }
  Invoke-Checked $bl $audit
  Assert-Output "$out\${name}_audit.json"
  Assert-Output "$out\${name}_before_after.png"
  Assert-Output "$out\${name}_build_metrics.json"
  Assert-Output "$out\${name}_rig.json"
  Invoke-Checked 'python' @('-I','scripts\kagari\quality_gate.py','--build',"$out\${name}_build_metrics.json",'--audit',"$out\${name}_audit.json",'--rig',"$out\${name}_rig.json",'--json',"$out\${name}_quality_gate.json")
  Assert-Output "$out\${name}_quality_gate.json"
  Write-Output 'Technical candidate gates passed; visual and runtime approval still required.'
} finally {
  Pop-Location
}
