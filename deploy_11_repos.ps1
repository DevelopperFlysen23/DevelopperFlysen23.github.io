# deploy_11_repos.ps1
# Deploys the 11 deployable project folders as SEPARATE GitHub repositories
# under the authenticated user, in English, with commits spread across
# several days so the contribution graph shows multiple squares.

param(
  [string] $Owner,
  [string] $Token,
  [string] $Visibility = "public"
)

# Token may also come from env to keep it off the command line.
if (-not $Token) { $Token = $env:GH_TOKEN }
if (-not $Owner)  { $Owner = $env:GH_OWNER }

$base = "C:\Users\SANI\OneDrive\Bureau\portfolio"
$projects = @(
  "anime-stream","dev-toolkit","resume-builder","blog-os","shop-demo",
  "robotics-lab","scada-view","iot-wire","iot-track","rag-copilot","ml-dashboard"
)

if (-not (Get-Command git -ErrorAction SilentlyContinue)) {
  Write-Error "Git is not installed."; exit 1
}
if (-not $Token) { Write-Error "No token provided (-Token or GH_TOKEN)."; exit 1 }

$cred = [Convert]::ToBase64String([Text.Encoding]::ASCII.GetBytes("$($Owner):$($Token)"))
$headers = @{ Authorization = "Basic $cred"; "User-Agent" = "deploy-script" }

# Resolve the authenticated login to build the no-reply email (attributes contributions).
try {
  $me = Invoke-RestMethod -Uri "https://api.github.com/user" -Headers $headers
  $login = $me.login
  Write-Host "Authenticated as: $login" -ForegroundColor Cyan
} catch {
  Write-Error "Cannot authenticate with the token: $($_.Exception.Message)"; exit 1
}
$gitName  = $login
$gitEmail = "$($login)@users.noreply.github.com"

$private = ($Visibility -eq "private")
$gitignore = @"
__pycache__/
*.pyc
*.pyo
node_modules/
.DS_Store
*.log
"@

$createUrl = "https://api.github.com/user/repos"
$total = $projects.Count

for ($i = 0; $i -lt $total; $i++) {
  $p = $projects[$i]
  $repo = $p
  $dir  = Join-Path $base $p
  Write-Host "`n===== [$i/$($total-1)] $repo =====" -ForegroundColor Cyan

  # 1) create the GitHub repo via REST API
  $body = @{ name = $repo; private = $private; auto_init = $false; has_wiki = $false } | ConvertTo-Json
  try {
    Invoke-RestMethod -Uri $createUrl -Method Post -Headers $headers -Body $body -ContentType "application/json" | Out-Null
    Write-Host "  repo created: https://github.com/$login/$repo"
  } catch {
    Write-Host "  repo create note: $($_.Exception.Message) (may already exist)"
  }

  # 2) spread commit date across distinct days (one repo per day, oldest first)
  $offsetDays = ($total - 1) - $i
  $commitDate = (Get-Date).Date.AddDays(-$offsetDays).AddHours($i % 24)
  $dateStr = $commitDate.ToString("yyyy-MM-ddTHH:mm:ss")

  # 3) init + commit locally (English history, attributed to the account)
  Push-Location $dir
  Set-Content -Path .gitignore -Value $gitignore -Encoding UTF8
  $env:GIT_AUTHOR_DATE    = $dateStr
  $env:GIT_COMMITTER_DATE = $dateStr
  git init | Out-Null
  git config user.name  "$gitName"
  git config user.email "$gitEmail"
  git add -A
  git commit -q -m "Initial commit: $repo"
  git branch -M main
  git remote remove origin -ErrorAction SilentlyContinue
  git remote add origin "https://github.com/$login/$repo.git"
  # push using token in the URL; output redirected so the token is not echoed
  $pushUrl = "https://$($Token)@github.com/$login/$repo.git"
  $pushOk = $true
  git push $pushUrl main *> "$base\push_$repo.log"
  if ($LASTEXITCODE -ne 0) { $pushOk = $false; Write-Host "  PUSH FAILED (see push_$repo.log)" -ForegroundColor Red }
  else { Write-Host "  pushed ($dateStr)" -ForegroundColor Green }
  Remove-Item Env:GIT_AUTHOR_DATE -ErrorAction SilentlyContinue
  Remove-Item Env:GIT_COMMITTER_DATE -ErrorAction SilentlyContinue
  Pop-Location
}

Write-Host "`nDONE. Repos under https://github.com/$login/" -ForegroundColor Green
