param(
  [string]$Url = "http://127.0.0.1:8877/?preview=vault",
  [string]$Out = "F:\bm-build\logs\shot.png",
  [int]$W = 1440,
  [int]$H = 950,
  [int]$Budget = 9000,
  [switch]$Dom
)
$edge = "C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
$ud = "F:\bm-build\logs\edge-" + ([guid]::NewGuid().ToString('N'))
if (Test-Path $Out) { Remove-Item $Out -Force }
$args = @(
  "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run",
  "--disable-extensions", "--disable-background-networking", "--mute-audio",
  "--user-data-dir=$ud", "--force-device-scale-factor=1",
  "--virtual-time-budget=$Budget", "--window-size=$W,$H",
  "--screenshot=$Out", $Url
)
if ($Dom) { $args = @($args | Where-Object { $_ -notlike '--screenshot=*' }); $args += "--dump-dom" }
$p = Start-Process -FilePath $edge -ArgumentList $args -PassThru -WindowStyle Hidden -RedirectStandardOutput "F:\bm-build\logs\dom.txt" -RedirectStandardError "F:\bm-build\logs\edge-err.txt"
try { Wait-Process -Id $p.Id -Timeout 45 -ErrorAction Stop } catch { Stop-Process -Id $p.Id -Force -ErrorAction SilentlyContinue }
Get-Process msedge -ErrorAction SilentlyContinue | Where-Object { $_.StartTime -gt (Get-Date).AddSeconds(-50) } | Stop-Process -Force -ErrorAction SilentlyContinue
Start-Sleep -Milliseconds 300
Remove-Item $ud -Recurse -Force -ErrorAction SilentlyContinue
if (Test-Path $Out) { "OK $Out $((Get-Item $Out).Length) bytes" } else { "NO IMAGE" }
if ($Dom) {
  $dom = Get-Content "F:\bm-build\logs\dom.txt" -Raw -ErrorAction SilentlyContinue
  if ($dom -match 'data-err="([^"]*)"') { "ERRORS: " + $Matches[1] } else { "ERRORS: none" }
}
