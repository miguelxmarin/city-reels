# City Reels installer for Windows. Paste in PowerShell:
#   irm https://raw.githubusercontent.com/miguelxmarin/city-reels/main/install.ps1 | iex
# Installs Claude Code if missing, downloads City Reels (no Git needed), installs the plugin, starts setup.
# Safe to run again: that is also how you update.
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
$home2 = $env:USERPROFILE
$root = Join-Path $home2 'CityReels'
$kit = Join-Path $root 'kit'
Write-Host ''
Write-Host 'City Reels installer' -ForegroundColor Yellow

# 1. Claude Code
$claude = $null
$cmd = Get-Command claude -ErrorAction SilentlyContinue
if ($cmd) { $claude = $cmd.Source }
if (-not $claude) {
  $claude = Join-Path $home2 '.local\bin\claude.exe'
  if (-not (Test-Path $claude)) {
    Write-Host 'Installing Claude Code...'
    Invoke-RestMethod https://claude.ai/install.ps1 | Invoke-Expression
  }
}
if (-not (Test-Path $claude)) { throw 'Claude Code did not install. Check your internet connection and run this line again.' }

# 2. Download the kit (zip, so Git is not needed)
Write-Host 'Downloading City Reels...'
$zip = Join-Path $env:TEMP 'city-reels.zip'
$tmp = Join-Path $env:TEMP 'city-reels-unzip'
Invoke-WebRequest 'https://github.com/miguelxmarin/city-reels/archive/refs/heads/main.zip' -OutFile $zip -UseBasicParsing
if (Test-Path $tmp) { Remove-Item $tmp -Recurse -Force }
Expand-Archive $zip $tmp -Force
New-Item -ItemType Directory -Force $root | Out-Null
if (Test-Path $kit) { Remove-Item $kit -Recurse -Force }
Move-Item (Join-Path $tmp 'city-reels-main') $kit
Remove-Item $zip, $tmp -Recurse -Force -ErrorAction SilentlyContinue

# 3. Install or update the plugin
Write-Host 'Installing the City Reels plugin...'
$ErrorActionPreference = 'Continue'
& $claude plugin marketplace add $kit 2>$null | Out-Null
& $claude plugin marketplace update city-reels 2>$null | Out-Null
& $claude plugin install city-reels@city-reels 2>$null | Out-Null
& $claude plugin update city-reels@city-reels 2>$null | Out-Null
$list = & $claude plugin list 2>&1 | Out-String
if ($list -notmatch 'city-reels') { throw 'The City Reels plugin did not install. Run this line again.' }

# 4. Start setup
Write-Host ''
Write-Host 'Installed. Claude is starting: log in if it asks, then it walks you through the rest.' -ForegroundColor Green
Set-Location $root
if (-not $env:CITYREELS_NO_LAUNCH) { & $claude '/city-reels:setup' }
