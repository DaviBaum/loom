# viewer.ps1 — live watchdog dashboard (run in its own window)
$Host.UI.RawUI.WindowTitle = "CEILING ROUTER - USAGE WATCHDOG (LIVE)"
$log = "C:\Users\Davi\loom\usage-watchdog\watchdog.log"
Write-Host "=====================================================" -ForegroundColor DarkCyan
Write-Host "  CEILING ROUTER CAMPAIGN - USAGE WATCHDOG (LIVE)" -ForegroundColor Cyan
Write-Host "  pauses fleet >=97% (or projected 99) ; auto-resumes at window reset" -ForegroundColor DarkCyan
Write-Host "=====================================================" -ForegroundColor DarkCyan
function Show-Line($line) {
  if (-not $line) { return }
  try { $o = $line | ConvertFrom-Json } catch { Write-Host $line; return }
  if ($o.PSObject.Properties.Name -contains "event") {
    $c = "Cyan"
    if ($o.event -match "PAUSED|STALL") { $c = "Red" }
    if ($o.event -match "RESUMED|PASSED") { $c = "Green" }
    Write-Host ("[{0}]  {1}   {2}" -f $o.ts, $o.event, $o.detail) -ForegroundColor $c
  } elseif ($o.ok) {
    $c = "Green"
    if ($o.five_hour_pct -ge 80) { $c = "Yellow" }
    if ($o.five_hour_pct -ge 93) { $c = "Red" }
    Write-Host ("[{0}]  5h window: {1,5:N1}%  (resets {2}Z)   weekly: {3,5:N1}%" -f $o.ts, $o.five_hour_pct, $o.five_hour_resets_at.Substring(11,5), $o.weekly_pct) -ForegroundColor $c
  } else {
    Write-Host ("[{0}]  PROBE ERROR: {1}" -f $o.ts, $o.error) -ForegroundColor Magenta
  }
}
Get-Content $log | ForEach-Object { Show-Line $_ }
Write-Host "--- live: waiting for next watchdog tick ---" -ForegroundColor DarkGray
Get-Content $log -Wait -Tail 0 | ForEach-Object { Show-Line $_ }