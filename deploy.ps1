# One-click deploy to GitHub Pages.
# Prerequisite: Git for Windows  ->  https://git-scm.com/download/win
# Usage:
#   powershell -ExecutionPolicy Bypass -File .\deploy.ps1 -User <your-github-name>
#   powershell -ExecutionPolicy Bypass -File .\deploy.ps1 -User <your-github-name> -Repo ppt-template-library

param(
  [Parameter(Mandatory = $true)][string]$User,
  [string]$Repo = "ppt-template-library",
  [string]$Email = ""
)

$ErrorActionPreference = "Stop"
$root = $PSScriptRoot
$git = Get-Command git -ErrorAction SilentlyContinue
if (-not $git) {
  Write-Host "git not found. Install Git for Windows first:" -ForegroundColor Yellow
  Write-Host "  https://git-scm.com/download/win"
  exit 1
}
if (-not $Email) { $Email = $User + "@users.noreply.github.com" }

Set-Location $root

if (-not (Test-Path (Join-Path $root ".git"))) {
  Write-Host "git init ..."
  & git init -b main 2>$null
  if ($LASTEXITCODE -ne 0) { & git init; & git checkout -b main }
}

& git config user.name $User
& git config user.email $Email

Write-Host "staging files ..."
& git add -A

$hasCommit = $true
& git rev-parse --verify HEAD 2>$null | Out-Null
if ($LASTEXITCODE -ne 0) { $hasCommit = $false }

if (-not $hasCommit) {
  & git commit -m "init: PPT template library"
} else {
  & git commit -m "update: templates"
  if ($LASTEXITCODE -ne 0) { Write-Host "nothing to commit" -ForegroundColor DarkGray }
}

$remote = "https://github.com/" + $User + "/" + $Repo + ".git"
$existing = & git remote 2>$null
if ($existing -contains "origin") {
  & git remote set-url origin $remote
} else {
  & git remote add origin $remote
}

Write-Host ""
Write-Host ("pushing to " + $remote) -ForegroundColor Cyan
Write-Host "first push asks you to sign in to GitHub in a browser window" -ForegroundColor DarkGray
& git push -u origin main

if ($LASTEXITCODE -eq 0) {
  Write-Host ""
  Write-Host "Done. Now enable Pages once:" -ForegroundColor Green
  Write-Host ("  https://github.com/" + $User + "/" + $Repo + "/settings/pages")
  Write-Host "  Source: Deploy from a branch  ->  main  /  (root)  ->  Save"
  Write-Host ("  Your site: https://" + $User + ".github.io/" + $Repo + "/")
}
