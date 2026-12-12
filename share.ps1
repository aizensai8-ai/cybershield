# share.ps1 - share CyberShield with a public https link, for as long as this window stays open.
#   Use:  powershell -ExecutionPolicy Bypass -File .\share.ps1
#
# How it works: CyberShield starts in "visitor mode" on 127.0.0.1:5055 (still only reachable from this
# laptop), and Cloudflare's free tunnel (tools\cloudflared.exe) gives it a random public link.
# Visitors: their links are checked but never saved, they can't see or clear the dashboard,
# and each visitor is rate-limited. Press Ctrl+C or close this window to stop sharing.
Set-Location -Path $PSScriptRoot
$py = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"
$cf = Join-Path $PSScriptRoot "tools\cloudflared.exe"
$port = 5055

if (-not (Test-Path $py)) { Write-Host "Run run.ps1 once first (it sets up Python)."; exit 1 }
if (-not (Test-Path $cf)) {
    Write-Host "tools\cloudflared.exe is missing. Download cloudflared-windows-amd64.exe from"
    Write-Host "https://github.com/cloudflare/cloudflared/releases and save it as tools\cloudflared.exe"
    exit 1
}
if (Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue) {
    Write-Host "Port $port is busy. Is share.ps1 already running in another window?"; exit 1
}

$logs = Join-Path $env:TEMP "cybershield-share"
New-Item -ItemType Directory -Force $logs | Out-Null
Get-ChildItem $logs -File | Remove-Item -ErrorAction SilentlyContinue

# Children share this window, so Ctrl+C or closing the window stops them too.
$env:CYBERSHIELD_PUBLIC = "1"
$env:CYBERSHIELD_PORT = "$port"
$app = Start-Process -FilePath $py -ArgumentList "app.py" -NoNewWindow -PassThru `
    -RedirectStandardOutput "$logs\app-out.log" -RedirectStandardError "$logs\app.log"
$tun = Start-Process -FilePath $cf -ArgumentList "tunnel", "--no-autoupdate", "--url", "http://127.0.0.1:$port" `
    -NoNewWindow -PassThru -RedirectStandardOutput "$logs\tunnel-out.log" -RedirectStandardError "$logs\tunnel.log"

try {
    Write-Host "Starting CyberShield and the Cloudflare tunnel..."
    $url = $null
    for ($i = 0; $i -lt 60 -and -not $url; $i++) {
        Start-Sleep -Seconds 1
        if ($app.HasExited -or $tun.HasExited) { break }
        $m = Select-String -Path "$logs\tunnel.log" -Pattern 'https://[a-z0-9-]+\.trycloudflare\.com' -ErrorAction SilentlyContinue |
            Select-Object -First 1
        if ($m) { $url = $m.Matches[0].Value }
    }
    if (-not $url) {
        Write-Host "Could not get a public link. Check your internet, then try again."
        Write-Host "Details: $logs\tunnel.log and $logs\app.log"
        exit 1
    }
    Set-Clipboard -Value $url
    Write-Host ""
    Write-Host "  CyberShield is shared at:  $url" -ForegroundColor Green
    Write-Host "  (copied - paste it in WhatsApp. It may take up to a minute to start working.)"
    Write-Host ""
    Write-Host "  Anyone with this link can use CyberShield while this window is open."
    Write-Host "  Their links are not saved and they cannot see your dashboard."
    Write-Host "  You can still use it here at http://127.0.0.1:$port"
    Write-Host ""
    Write-Host "  Press Ctrl+C (or close this window) to stop sharing."
    while (-not $app.HasExited -and -not $tun.HasExited) { Start-Sleep -Seconds 1 }
    if ($app.HasExited) { Write-Host "CyberShield stopped. Details: $logs\app.log" }
    if ($tun.HasExited) { Write-Host "The tunnel stopped. Details: $logs\tunnel.log" }
}
finally {
    # /T also stops the real Python that the venv's python.exe starts inside it.
    foreach ($p in @($tun, $app)) { if ($p -and -not $p.HasExited) { taskkill /T /F /PID $p.Id 2>&1 | Out-Null } }
    Write-Host "Sharing stopped. The public link no longer works."
}
