<#
.SYNOPSIS
    Jalankan Local Web Studio Radian Design di 127.0.0.1:8420.
#>
param(
    [int]$Port = 8420,
    [switch]$NoBrowser
)

$RepoRoot = Split-Path -Parent $PSScriptRoot
Push-Location $RepoRoot
try {
    $argsList = @("studio", "--port", "$Port", "--reload")
    if ($NoBrowser) { $argsList += "--no-browser" }
    uv run radian-design @argsList
}
finally {
    Pop-Location
}
