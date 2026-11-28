# Makes the Gemini web-search tier OFF by default (empty model) in app\config.py.
# Run from the PROJECT folder:  .\tools\set_gemini_search_default.ps1
# Safe to run twice. Keeps a backup in %TEMP%.
$path = "app\config.py"
if (-not (Test-Path -LiteralPath $path)) { Write-Host "Run this from the project folder (app\config.py not found)." -ForegroundColor Red; exit 1 }
$text = Get-Content -LiteralPath $path -Raw
Copy-Item -LiteralPath $path -Destination (Join-Path $env:TEMP "config.backup2.py") -Force
$nl = "`r`n"
if ($text.Contains('"GEMINI_SEARCH_MODEL", "gemini-2.5-flash"')) {
  $text = $text.Replace('"GEMINI_SEARCH_MODEL", "gemini-2.5-flash"', '"GEMINI_SEARCH_MODEL", ""')
  Write-Host "Changed the default GEMINI_SEARCH_MODEL to empty (web search via Gemini is now off)." -ForegroundColor Green
}
elseif ($text -match "GEMINI_SEARCH_MODEL") {
  Write-Host "GEMINI_SEARCH_MODEL already exists with another default - left unchanged."
}
else {
  $anchor = 'RATE_LIMIT_DRUG_INTERACTIONS: str = os.getenv("RATE_LIMIT_DRUG_INTERACTIONS", "20/minute")'
  if (-not $text.Contains($anchor)) { Write-Host "Could not find the RATE_LIMIT_DRUG_INTERACTIONS line in config.py. Tell Claude." -ForegroundColor Red; exit 1 }
  $add = $nl + $nl + '    # Gemini + Google Search grounding for medicine info. EMPTY = off (default).' + $nl +
    '    GEMINI_SEARCH_MODEL: str = os.getenv("GEMINI_SEARCH_MODEL", "")' + $nl +
    '    RATE_LIMIT_DRUG_INFO: str = os.getenv("RATE_LIMIT_DRUG_INFO", "10/minute")'
  $text = $text.Replace($anchor, $anchor + $add)
  Write-Host "Added GEMINI_SEARCH_MODEL (off) and RATE_LIMIT_DRUG_INFO to app\config.py" -ForegroundColor Green
}
[System.IO.File]::WriteAllText((Resolve-Path -LiteralPath $path).Path, $text, (New-Object System.Text.UTF8Encoding($false)))
