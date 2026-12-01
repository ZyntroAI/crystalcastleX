File created successfully at: C:\Users\SNAP\Dola\chats\2026-12-01\new-chat-2\crystalcastleX\scripts\start_pg.ps1

# CrystalCastleX — bring up a real local Postgres + pgvector container.
# Runs detached; progress goes to .logs/docker-pg.log.
# Usage: powershell -ExecutionPolicy Bypass -File scripts/start_pg.ps1
$ErrorActionPreference = 'Continue'
$repoRoot = Split-Path $PSScriptRoot -Parent
$logDir  = Join-Path $repoRoot '.logs'
New-Item -ItemType Directory -Force $logDir | Out-Null
$log = Join-Path $logDir 'docker-pg.log'

function Log([string]$m) {
    $line = "{0} {1}" -f (Get-Date -Format 'HH:mm:ss'), $m
    Add-Content -LiteralPath $log -Value $line
}

Set-Content -LiteralPath $log -Value ("start " + (Get-Date))

# 1. Ensure Docker Desktop (engine comes up after the GUI accepts defaults)
$dd = 'C:\Users\SNAP\AppData\Local\Programs\DockerDesktop\Docker Desktop.exe'
if (-not (Get-Process 'Docker Desktop' -ErrorAction SilentlyContinue)) {
    if (Test-Path $dd) {
        Start-Process $dd
        Log 'launched Docker Desktop'
    } else {
        Log 'FATAL Docker Desktop.exe not found'
        exit 1
    }
} else {
    Log 'Docker Desktop already running'
}

# 2. Wait for the engine named pipe (up to ~8 minutes)
$ready = $false
for ($i = 0; $i -lt 48; $i++) {
    Start-Sleep 10
    if (Test-Path '\\.\pipe\docker_engine') { $ready = $true; break }
    if ($i % 3 -eq 0) { Log ("waiting engine {0}" -f $i) }
}
if (-not $ready) { Log 'FATAL ENGINE_TIMEOUT (Docker Desktop GUI may need one-time acceptance)'; exit 1 }
Log 'ENGINE_READY'

# 3. Pull the pgvector image (PostgreSQL 16 + vector extension)
Log 'pulling pgvector/pgvector:pg16 ...'
& docker pull pgvector/pgvector:pg16 2>&1 | ForEach-Object { Log ("pull: " + $_) }
if ($LASTEXITCODE -ne 0) { Log ('FATAL PULL_FAILED exit=' + $LASTEXITCODE); exit 1 }
Log 'PULL_OK'

# 4. Recreate the container with the backend's expected credentials
& docker rm -f crystal-pg 2>&1 | Out-Null
& docker run -d --name crystal-pg `
    -e P
---
This content is too long to show in full.
