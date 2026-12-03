# Export a .pptx into per-slide PNGs and lay them out as a template-library entry.
# Usage:
#   powershell -ExecutionPolicy Bypass -File .\tools\export-slides.ps1 -Pptx "C:\path\deck.pptx" -Slug "my-deck"
# Notes:
#   Some decks saved by WPS cannot be opened by PowerPoint. -Engine wps forces WPS;
#   the default "auto" tries PowerPoint first and falls back to WPS.

param(
  [Parameter(Mandatory = $true)][string]$Pptx,
  [Parameter(Mandatory = $true)][string]$Slug,
  [int]$Width = 1280,
  [int]$Height = 720,
  [ValidateSet("auto", "powerpoint", "wps")][string]$Engine = "auto"
)

$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
$dir = Join-Path $root ("templates\" + $Slug)
$out = Join-Path $dir "slides"
$deck = Join-Path $dir "deck.pptx"

New-Item -ItemType Directory -Force -Path $dir | Out-Null
New-Item -ItemType Directory -Force -Path $out | Out-Null
Copy-Item -LiteralPath $Pptx -Destination $deck -Force
Get-ChildItem $out -File | Remove-Item -Force

function Invoke-PowerPointExport($deckPath, $outDir) {
  $app = New-Object -ComObject PowerPoint.Application
  try {
    $app.Visible = -1
    $pres = $app.Presentations.Open($deckPath, -1, 0, -1)
    try {
      $pres.Export($outDir, "PNG", $Width, $Height)
      return $pres.Slides.Count
    } finally { $pres.Close() }
  } finally {
    $app.Quit()
    try { [void][System.Runtime.InteropServices.Marshal]::ReleaseComObject($app) } catch {}
  }
}

function Invoke-WpsExport($deckPath, $outDir) {
  $app = New-Object -ComObject Kwpp.Application
  try {
    $pres = $app.Presentations.Open($deckPath)
    try {
      $n = $pres.Slides.Count
      for ($i = 1; $i -le $n; $i++) {
        $pres.Slides.Item($i).Export((Join-Path $outDir ("s" + $i + ".png")), "PNG", $Width, $Height)
      }
      return $n
    } finally { $pres.Close() }
  } finally {
    $app.Quit()
    try { [void][System.Runtime.InteropServices.Marshal]::ReleaseComObject($app) } catch {}
  }
}

$used = $null
$count = 0
if ($Engine -ne "wps") {
  try {
    $count = Invoke-PowerPointExport $deck $out
    $used = "PowerPoint"
  } catch {
    Write-Host ("PowerPoint export failed: " + $_.Exception.Message)
    if ($Engine -eq "powerpoint") { throw }
  }
}
if (-not $used) {
  $count = Invoke-WpsExport $deck $out
  $used = "WPS"
}

# PowerPoint names exports per UI language (Slide1.PNG / 幻灯片1.PNG). Renumber them to s1.png, s2.png, ...
if ($used -eq "PowerPoint") {
  $files = Get-ChildItem $out -File | Sort-Object { [int]([regex]::Match($_.Name, "(\d+)").Groups[1].Value) }
  $i = 0
  foreach ($f in $files) {
    $i++
    $target = Join-Path $out ("s" + $i + ".png")
    if ($f.FullName -ne $target) { Move-Item -LiteralPath $f.FullName -Destination $target -Force }
  }
}

Write-Host ("[" + $used + "] exported " + $count + " slides -> " + $out)
Write-Host "Next: write meta.json, then run: node generate.mjs"
