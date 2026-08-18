# usage-probe.ps1 — Claude 5h/7d usage probe for the Ceiling Router campaign watchdog.
# Hits the same endpoint /usage uses, appends one JSON status line to watchdog.log,
# mirrors it to last.json, prints it. Exit 1 on probe failure. Never prints the token.
param([string]$LogPath = "C:\Users\Davi\loom\usage-watchdog\watchdog.log")
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
$credPath = "$env:USERPROFILE\.claude\.credentials.json"
try {
  $tok = (Get-Content $credPath -Raw | ConvertFrom-Json).claudeAiOauth.accessToken
  $h = @{ "Authorization" = "Bearer $tok"; "anthropic-beta" = "oauth-2025-04-20" }
  $r = Invoke-RestMethod -Uri "https://api.anthropic.com/api/oauth/usage" -Headers $h -Method Get
  $out = [ordered]@{
    ts                  = (Get-Date).ToUniversalTime().ToString("yyyy-MM-ddTHH:mm:ssZ")
    five_hour_pct       = $r.five_hour.utilization
    five_hour_resets_at = $r.five_hour.resets_at
    weekly_pct          = $r.seven_day.utilization
    weekly_resets_at    = $r.seven_day.resets_at
    ok                  = $true
  }
} catch {
  $out = [ordered]@{
    ts    = (Get-Date).ToUniversalTime().ToString("yyyy-MM-ddTHH:mm:ssZ")
    ok    = $false
    error = $_.Exception.Message
  }
}
$json = ($out | ConvertTo-Json -Compress)
Add-Content -Path $LogPath -Value $json -Encoding utf8
$json | Set-Content -Path "C:\Users\Davi\loom\usage-watchdog\last.json" -Encoding utf8
$json
if (-not $out.ok) { exit 1 }