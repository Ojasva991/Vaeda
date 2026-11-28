# Adds "Terms of Use / Privacy Policy" links to the sidebar (2 small edits).
# Run from the PROJECT folder:  .\tools\add_legal_links_to_sidebar.ps1
# Needs frontend\src\components\LegalLinks.jsx (from legal_links_patch.zip). Safe to run twice.
$path = "frontend\src\components\layout\Sidebar.jsx"
if (-not (Test-Path -LiteralPath $path)) { Write-Host "Run this from the project folder (Sidebar.jsx not found)." -ForegroundColor Red; exit 1 }
if (-not (Test-Path -LiteralPath "frontend\src\components\LegalLinks.jsx")) { Write-Host "LegalLinks.jsx is missing. Extract legal_links_patch.zip first." -ForegroundColor Red; exit 1 }
$text = Get-Content -LiteralPath $path -Raw
if ($text.Contains("<LegalLinks")) { Write-Host "Already added - nothing to do."; exit 0 }
$importAnchor = 'import { Button } from "@/components/ui/button";'
$rowAnchor = '<div className="flex items-center gap-3 rounded-[var(--radius-control)] px-2 py-2">'
if (-not $text.Contains($importAnchor) -or -not $text.Contains($rowAnchor)) {
  Write-Host "Sidebar.jsx looks different from what I expected. Tell Claude (do not edit by hand)." -ForegroundColor Red; exit 1
}
Copy-Item -LiteralPath $path -Destination (Join-Path $env:TEMP "Sidebar.backup.jsx") -Force
$nl = if ($text.Contains("`r`n")) { "`r`n" } else { "`n" }
$text = $text.Replace($importAnchor, $importAnchor + $nl + 'import { LegalLinks } from "@/components/LegalLinks";')
$text = $text.Replace($rowAnchor, '<LegalLinks className="mb-2 px-3 text-[var(--color-abyss-ink-faint)]" />' + $nl + '        ' + $rowAnchor)
[System.IO.File]::WriteAllText((Resolve-Path -LiteralPath $path).Path, $text, (New-Object System.Text.UTF8Encoding($false)))
Write-Host "Added the legal links to the sidebar." -ForegroundColor Green
