File created successfully at: C:\Users\SNAP\Dola\chats\2026-12-01\new-chat-2\crystalcastleX\scripts\probe_api.ps1

# CrystalCastleX API probe v2 — exercises DB status, persistence, RAG ingest/search.
# Usage: powershell -ExecutionPolicy Bypass -File scripts/probe_api.ps1 -Base http://127.0.0.1:8123
param(
    [string]$Base = 'http://127.0.0.1:8123',
    [string]$OutFile = ''
)
$ErrorActionPreference = 'Continue'

function Probe {
    param([string]$Method, [string]$Path, $Body, $Headers)
    $p = @{ Method = $Method; Uri = ($Base + $Path); ContentType = 'application/json'; UseBasicParsing = $true; TimeoutSec = 15 }
    if ($Headers) { $p['Headers'] = $Headers }
    if ($null -ne $Body) { $p['Body'] = ($Body | ConvertTo-Json -Depth 6 -Compress) }
    try {
        $r = Invoke-WebRequest @p
        $detail = $null
        try { $detail = ($r.Content | ConvertFrom-Json) } catch { $detail = $r.Content }
        [pscustomobject]@{ method = $Method; path = $Path; status = $r.StatusCode; ok = ($r.StatusCode -lt 300); detail = $detail }
    } catch {
        $sc = $null
        if ($_.Exception.Response) { $sc = [int]$_.Exception.Response.StatusCode }
        [pscustomobject]@{ method = $Method; path = $Path; status = $sc; ok = $false; detail = $_.Exception.Message }
    }
}

$rows = @()
$rows += Probe 'GET' '/api/health'
$rows += Probe 'GET' '/api/db/status'
$rows += Probe 'GET' '/api/version'
$rows += Probe 'GET' '/api/feat'
$rows += Probe 'GET' '/api/pkb'
$rows += Probe 'GET' '/api/auth/status'
$rows += Probe 'GET' '/api/rooms'
$rows += Probe 'POST' '/api/rooms' @{ name = 'qa-thai'; topic = 'ทดสอบห้อง RAG ภาษาไทย' }
$rows += Probe 'GET' '/api/evidence'
$rows += Probe 'POST' '/api/evidence' @{ content = 'RAG retrieves ranked documents before answering'; source = 'README.md'; credibility = 0.8 }
$rows += Probe 'POST' '/api/rag/ingest' @{
    title   = 'RAG basics'
    content = 'Retrieval-Augmented Generation searches stored documents with vector similarity, then grounds t
---
This content is too long to show in full.
