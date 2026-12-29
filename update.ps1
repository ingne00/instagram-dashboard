# Copy the 48h reel metrics into the public dashboard and push it.
# Called at the end of G:\works\insta_queue\metrics_48h.ps1 (daily 10:00) and safe to run by hand.
$ErrorActionPreference = 'Continue'
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$repo = 'G:\works\instagram-dashboard'
$log = "$repo\update_log.txt"
function Write-Log($m) { Add-Content -Encoding utf8 -Path $log -Value ("[{0}] {1}" -f (Get-Date -Format 'yyyy-MM-dd HH:mm'), $m) }

Copy-Item -Force 'G:\works\insta_queue\metrics.csv' "$repo\data\metrics.csv"
& "C:\Users\Jeong Hee-seok\AppData\Local\Programs\Python\Python312\python.exe" "$repo\sync_deer.py" | Out-Null   # 0deerr0 numbers from the 영상 tab's 09:00 collection
Set-Location $repo
git add data/metrics.csv data/deer.csv data/notes.json data/accounts.json index.html 2>$null
$changed = git diff --cached --name-only
# 12/19 notes.json keys broke the public page for hours; never push a page that does not render.
$chk = node "$repo\tools\check_render.js" 2>&1 | Out-String
if ($LASTEXITCODE -ne 0) { Write-Log ("render check FAILED, not pushed: " + ($chk -split "`n" | Select-Object -First 3) -join ' / '); git reset -q; exit 1 }
if (-not $changed) { Write-Log 'no change'; exit }
$now = Get-Date -Format 'yyyy-MM-dd HH:mm'
Set-Content -Encoding utf8 -Path "$repo\data\updated.json" -Value ('{"at": "' + $now + '"}')
git add data/updated.json
git commit -q -m "data: metrics $now"
git push -q origin main 2>&1 | Out-Null
if ($LASTEXITCODE -eq 0) { Write-Log "pushed ($($changed -join ', '))" } else { Write-Log 'push FAILED' }
