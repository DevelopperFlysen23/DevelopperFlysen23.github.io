# enable_pages.ps1
# Enables GitHub Pages (from branch "main", folder "/") on the 11 project repos.
# Run with:  .\enable_pages.ps1 -Token "ghp_xxx"
# Or set env:  $env:GH_TOKEN="ghp_xxx"; .\enable_pages.ps1

param(
  [string] $Token,
  [string] $Owner = "DevelopperFlysen23"
)

if (-not $Token) { $Token = $env:GH_TOKEN }
if (-not $Token) { Write-Error "No token. Pass -Token or set GH_TOKEN."; exit 1 }

$repos = @(
  "anime-stream","dev-toolkit","resume-builder","blog-os","shop-demo",
  "robotics-lab","scada-view","iot-wire","iot-track","rag-copilot","ml-dashboard"
)

$cred = [Convert]::ToBase64String([Text.Encoding]::ASCII.GetBytes("$($Owner):$($Token)"))
$headers = @{
  Authorization = "Basic $cred"
  "User-Agent"  = "enable-pages"
  Accept        = "application/vnd.github+json"
}

foreach ($repo in $repos) {
  $url  = "https://api.github.com/repos/$Owner/$repo/pages"
  $body = @{ source = @{ branch = "main"; path = "/" } } | ConvertTo-Json -Compress
  try {
    Invoke-RestMethod -Uri $url -Method Post -Headers $headers -Body $body -ContentType "application/json" | Out-Null
    Write-Host "ENABLED  $repo -> https://$Owner.github.io/$repo/" -ForegroundColor Green
  } catch {
    $msg = $_.Exception.Message
    if ($msg -match "409|already") {
      Write-Host "ALREADY  $repo (Pages already enabled)" -ForegroundColor Yellow
    } else {
      Write-Host "FAILED  $repo : $msg" -ForegroundColor Red
    }
  }
}

Write-Host "`nDone. Wait ~1 min, then open https://$Owner.github.io/<repo>/" -ForegroundColor Cyan
