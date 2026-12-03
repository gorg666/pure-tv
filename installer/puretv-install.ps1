# Pure TV installer for Windows (UNTESTED — community feedback welcome)
param(
  [string]$Target = $env:PURETV_TARGET,
  [string]$Profile,
  [string]$Apk,
  [ValidateSet("safe","extreme","all")]
  [string]$Apply
)

$ErrorActionPreference = "Stop"
$Root = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path

if (-not (Get-Command adb -ErrorAction SilentlyContinue)) {
  Write-Error "adb not found on PATH"
}

if (-not $Target) {
  $Target = Read-Host "ADB host:port"
}

$Engine = Join-Path $Root "engine"
$env:PYTHONPATH = "$Engine;$env:PYTHONPATH"

Write-Host "Discovering device..."
python -m puretv.cli $Target discover

if (-not $Profile) {
  $Profile = Read-Host "Profile YAML path"
}

python -m puretv.cli $Target dry-run --profile $Profile --mode safe

if ($Apply) {
  $Snap = Join-Path $Root "backups\snapshot-$(Get-Date -Format yyyyMMddTHHmmss).json"
  New-Item -ItemType Directory -Force -Path (Join-Path $Root "backups") | Out-Null
  python -m puretv.cli $Target apply --profile $Profile --mode $Apply --yes --snapshot $Snap
}

if ($Apk) {
  adb -s $Target install -r $Apk
}

python (Join-Path $Root "benchmarks\bench_mem.py") $Target --samples 3
Write-Host "See docs/RECOVERY.md for rollback steps."