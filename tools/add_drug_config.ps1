# Adds two settings to app\config.py for the web medicine lookup.
# Run from the PROJECT folder:  .\tools\add_drug_config.ps1
# Safe to run twice. Keeps a backup in %TEMP%.
$path = "app\config.py"
if (-not (Test-Path -LiteralPath $path)) { Write-Host "Run this from the project folder (app\config.py not found)." -ForegroundColor Red; exit 1 }
$text = Get-Content -LiteralPath $path -Raw
if ($text -match "GEMINI_SEARCH_MODEL") { Write-Host "Already added - nothing to do."; exit 0 }
$anchor = 'RATE_LIMIT_DRUG_INTERACTIONS: str = os.getenv("RATE_LIMIT_DRUG_INTERACTIONS", "20/minute")'
if (-not $text.Contains($anchor)) { Write-Host "Could not find the RATE_LIMIT_DRUG_INTERACTIONS line in config.py. Tell Claude." -ForegroundColor Red; exit 1 }
Copy-Item -LiteralPath $path -Destination (Join-Path $env:TEMP "config.backup.py") -Force
$nl = "`r`n"
$add = $nl + $nl + '    # Web-grounded medicine info (Gemini + Google Search grounding). Needs its OWN model' + $nl +
  '    # setting: grounding is only offered on some models on the free tier.' + $nl +
  '    GEMINI_SEARCH_MODEL: str = os.getenv("GEMINI_SEARCH_MODEL", "gemini-2.5-flash")' + $nl +
  '    RATE_LIMIT_DRUG_INFO: str = os.getenv("RATE_LIMIT_DRUG_INFO", "10/minute")'
$text = $text.Replace($anchor, $anchor + $add)
[System.IO.File]::WriteAllText((Resolve-Path -LiteralPath $path).Path, $text, (New-Object System.Text.UTF8Encoding($false)))
Write-Host "Added GEMINI_SEARCH_MODEL and RATE_LIMIT_DRUG_INFO to app\config.py" -ForegroundColor Green
