# Registers the new /consent route in app\main.py (2 small edits).
# Run from the PROJECT folder:  .\tools\register_consent_router.ps1
# Safe to run twice. Keeps a backup in %TEMP%.
$path = "app\main.py"
if (-not (Test-Path -LiteralPath $path)) { Write-Host "Run this from the project folder (app\main.py not found)." -ForegroundColor Red; exit 1 }
$text = Get-Content -LiteralPath $path -Raw
if ($text.Contains("consent.router")) { Write-Host "Already registered - nothing to do."; exit 0 }

$importOld = "from app.routes import admin_analytics, admin_users,"
$includeOld = "app.include_router(drug_interactions.router)"
if (-not $text.Contains($importOld) -or -not $text.Contains($includeOld)) {
  Write-Host "main.py looks different from what I expected. Tell Claude (do not edit by hand)." -ForegroundColor Red; exit 1
}
Copy-Item -LiteralPath $path -Destination (Join-Path $env:TEMP "main.backup.py") -Force
$nl = if ($text.Contains("`r`n")) { "`r`n" } else { "`n" }
$text = $text.Replace($importOld, "from app.routes import admin_analytics, admin_users, consent,")
$text = $text.Replace($includeOld, $includeOld + $nl + "app.include_router(consent.router)")
[System.IO.File]::WriteAllText((Resolve-Path -LiteralPath $path).Path, $text, (New-Object System.Text.UTF8Encoding($false)))
Write-Host "Registered the /consent route in app\main.py" -ForegroundColor Green
