# Replaces the retired Vercel address with your Cloudflare address in the SEO files.
# Run from the PROJECT folder:  .\tools\fix_site_url.ps1
# Safe to run twice. Your files are in git, so "git diff" shows exactly what changed.
$new = "https://mediassist.perproject0101.workers.dev"
$oldFull = "https://medi-assist-nu.vercel.app"
$oldHost = "medi-assist-nu.vercel.app"
$newHost = $new.Substring(8)
$files = @(
  "frontend\public\robots.txt",
  "frontend\public\sitemap.xml",
  "frontend\src\components\Seo.jsx",
  "frontend\.env.example",
  "frontend\index.html",
  "README.md"
)
foreach ($f in $files) {
  if (-not (Test-Path -LiteralPath $f)) { Write-Host "skip (not found): $f"; continue }
  $text = Get-Content -LiteralPath $f -Raw
  $updated = $text.Replace($oldFull, $new).Replace($oldHost, $newHost)
  if ($updated -ne $text) {
    [System.IO.File]::WriteAllText((Resolve-Path -LiteralPath $f).Path, $updated, (New-Object System.Text.UTF8Encoding($false)))
    Write-Host "updated: $f" -ForegroundColor Green
  } else { Write-Host "no change: $f" }
}
Write-Host "Now set VITE_SITE_URL = $new in Cloudflare's build variables."
