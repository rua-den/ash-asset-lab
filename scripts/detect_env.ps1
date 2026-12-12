# Detect hardware/software relevant to the pipeline. Read-only. Writes reports/env.json
$ErrorActionPreference = 'SilentlyContinue'
$root = Split-Path $PSScriptRoot -Parent
New-Item -ItemType Directory -Force "$root\reports" | Out-Null

function Find-Blender {
    if ($env:BLENDER_EXE -and (Test-Path $env:BLENDER_EXE)) { return $env:BLENDER_EXE }
    $c = Get-Command blender.exe
    if ($c) { return $c.Source }
    Get-ChildItem "C:\Program Files\Blender Foundation" -Directory |
        Sort-Object Name -Descending | ForEach-Object { "$($_.FullName)\blender.exe" } |
        Where-Object { Test-Path $_ } | Select-Object -First 1
}

$gpu = (nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv,noheader) -join ''
$bl = Find-Blender
$blVer = if ($bl) { (& $bl --version | Select-Object -First 1) } else { $null }
$env_ = [ordered]@{
    os        = (Get-CimInstance Win32_OperatingSystem).Caption
    gpu       = $gpu
    ram_gb    = [math]::Round((Get-CimInstance Win32_ComputerSystem).TotalPhysicalMemory / 1GB, 1)
    python    = (python --version) -join ''
    node      = (node --version) -join ''
    git       = (git --version) -join ''
    ollama    = [bool](Get-Command ollama)
    blender   = $bl
    blender_version = $blVer
}
$env_ | ConvertTo-Json | Set-Content "$root\reports\env.json" -Encoding utf8
$env_ | ConvertTo-Json
