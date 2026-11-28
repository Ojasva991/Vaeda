# Adds the Android permissions the native features need.
# Run from the "frontend" folder:  .\tools\patch_android_manifest.ps1
# Safe to run twice (skips lines that already exist). Makes a backup in %TEMP%.

$path = "android\app\src\main\AndroidManifest.xml"
if (-not (Test-Path -LiteralPath $path)) {
  Write-Host "AndroidManifest.xml not found. Run this from the frontend folder." -ForegroundColor Red
  exit 1
}

$xml = Get-Content -LiteralPath $path -Raw
$items = @(
  @{ key = 'android.permission.ACCESS_COARSE_LOCATION'; text = '<uses-permission android:name="android.permission.ACCESS_COARSE_LOCATION" />' },
  @{ key = 'android.permission.ACCESS_FINE_LOCATION';   text = '<uses-permission android:name="android.permission.ACCESS_FINE_LOCATION" />' },
  @{ key = 'android.permission.RECORD_AUDIO';           text = '<uses-permission android:name="android.permission.RECORD_AUDIO" />' },
  @{ key = 'android.permission.SCHEDULE_EXACT_ALARM';   text = '<uses-permission android:name="android.permission.SCHEDULE_EXACT_ALARM" />' },
  @{ key = 'android.speech.RecognitionService';         text = '<queries><intent><action android:name="android.speech.RecognitionService" /></intent></queries>' }
)

$add = @()
foreach ($i in $items) {
  if ($xml -notmatch [regex]::Escape($i.key)) { $add += "    " + $i.text }
}
if ($add.Count -eq 0) { Write-Host "Nothing to add - manifest already has everything."; exit 0 }

Copy-Item -LiteralPath $path -Destination (Join-Path $env:TEMP "AndroidManifest.backup.xml") -Force
$block = ($add -join "`r`n") + "`r`n</manifest>"
$xml = $xml.Replace("</manifest>", $block)
[System.IO.File]::WriteAllText((Resolve-Path -LiteralPath $path).Path, $xml, (New-Object System.Text.UTF8Encoding($false)))
Write-Host "Added $($add.Count) item(s) to AndroidManifest.xml" -ForegroundColor Green
