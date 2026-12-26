# SIDQ Premium Montaj — Windows o'rnatish (PowerShell). Faqat bepul vositalar.
# Ishlatish:  powershell -ExecutionPolicy Bypass -File install.ps1 [-Library "D:\SIDQ-PREMIUM-MEDIA"]
param([string]$Library = "D:\SIDQ-PREMIUM-MEDIA")
$ErrorActionPreference = "Continue"
$Skill = Split-Path -Parent $PSScriptRoot
Write-Host "== SIDQ Premium Montaj o'rnatish ==" -ForegroundColor Cyan

# 1) Global skill: %USERPROFILE%\.claude\skills\sidq-premium-montaj
$Dst = Join-Path $env:USERPROFILE ".claude\skills\sidq-premium-montaj"
if (Test-Path $Dst) {
  $Bak = "$Dst.bak-" + (Get-Date -Format "yyyyMMdd-HHmmss")
  Write-Host "Eski skill zaxiralanmoqda: $Bak"
  Move-Item $Dst $Bak
}
New-Item -ItemType Directory -Force -Path $Dst | Out-Null
Copy-Item -Recurse -Force (Join-Path $Skill "*") $Dst -Exclude node_modules
Write-Host "Skill ko'chirildi: $Dst" -ForegroundColor Green

# 2) Vositalar
function Need($cmd, $wingetId) {
  if (Get-Command $cmd -ErrorAction SilentlyContinue) { Write-Host "OK  $cmd"; return }
  Write-Host "YO'Q $cmd → winget install $wingetId" -ForegroundColor Yellow
  try { winget install --id $wingetId -e --accept-source-agreements --accept-package-agreements } catch { Write-Host "winget xato: $_" }
}
Need "ffmpeg" "Gyan.FFmpeg"
Need "python" "Python.Python.3.12"
Need "node" "OpenJS.NodeJS.LTS"
$env:Path = [Environment]::GetEnvironmentVariable("Path","Machine") + ";" + [Environment]::GetEnvironmentVariable("Path","User")

# 3) Python kutubxonalar (bepul)
python -m pip install --upgrade pip | Out-Null
python -m pip install -r (Join-Path $PSScriptRoot "requirements.txt")

# 4) Media kutubxona (30 papka)
python (Join-Path $Dst "scripts\sidq_montaj.py") init-library $Library

# 5) Tekshiruv
python (Join-Path $Dst "scripts\sidq_montaj.py") doctor
Write-Host ""
Write-Host "Tayyor. Claude Code ni qayta oching. Buyruq: 'MANTAJ QIL' + video." -ForegroundColor Cyan
Write-Host "Whisper modeli birinchi transkriptda yuklanadi (medium ≈1.5 GB, internet kerak)."
