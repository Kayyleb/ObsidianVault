# Headless sync for the vault on Windows: commit local changes, pull (merge), push.
# Usage: powershell -File vault-sync.ps1 [path-to-vault]
param([string]$Vault = (Split-Path -Parent $PSScriptRoot))

$ErrorActionPreference = 'Stop'
Set-Location $Vault
$stamp = Get-Date -Format 'yyyy-MM-dd HH:mm:ss'
$hostName = $env:COMPUTERNAME

function Invoke-Git {
    git @args
    if ($LASTEXITCODE -ne 0) { throw "git $($args -join ' ') failed ($LASTEXITCODE)" }
}

if (Test-Path '.git/index.lock') { Write-Output "[$stamp] git busy, skipping"; exit 0 }

if ((Test-Path '.git/MERGE_HEAD') -or (Test-Path '.git/rebase-merge') -or (Test-Path '.git/rebase-apply')) {
    Write-Error "[$stamp] unresolved merge in $Vault - fix it, then run again"; exit 1
}

Invoke-Git add -A
git diff --cached --quiet
if ($LASTEXITCODE -ne 0) { Invoke-Git commit -q -m "vault sync: $hostName $stamp" }

git pull --no-rebase --no-edit -q
if ($LASTEXITCODE -ne 0) {
    Write-Error "[$stamp] merge conflict in $Vault - resolve the files marked <<<<<<< and commit"; exit 1
}

Invoke-Git push -q
Write-Output "[$stamp] synced"
