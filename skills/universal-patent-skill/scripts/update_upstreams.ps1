$ErrorActionPreference = "Continue"
$upDir = Join-Path $PSScriptRoot "..\upstream"
if (-not (Test-Path $upDir)) {
    Write-Error "Upstream directory not found: $upDir"
    exit 1
}

Get-ChildItem -Path $upDir -Directory | ForEach-Object {
    Write-Host "=== Updating $($_.Name) ===" -ForegroundColor Cyan
    Push-Location $_.FullName
    if (Test-Path ".git") {
        git pull --ff-only
    } else {
        Write-Warning "Skipping $($_.Name): not a git repository."
    }
    Pop-Location
}
Write-Host "All upstream patent skill repositories processed." -ForegroundColor Green
