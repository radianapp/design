<#
.SYNOPSIS
    Radian Design CLI wrapper (`design studio`, `design lint`, `design export`, `design check`).
#>
param(
    [Parameter(ValueFromRemainingArguments = $true)]
    [string[]]$CliArgs
)

$ErrorActionPreference = "Stop"
$RepoRoot = Split-Path -Parent $PSScriptRoot

Push-Location $RepoRoot
try {
    if (-not $CliArgs -or $CliArgs.Count -eq 0) {
        uv run radian-design --help
        exit $LASTEXITCODE
    }

    switch ($CliArgs[0]) {
        "test" {
            $rest = if ($CliArgs.Count -gt 1) { $CliArgs[1..($CliArgs.Count - 1)] } else { @() }
            uv run pytest @rest
            exit $LASTEXITCODE
        }
        "check" {
            uv run ruff check src tests
            if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
            uv run pytest
            exit $LASTEXITCODE
        }
        default {
            uv run radian-design @CliArgs
            exit $LASTEXITCODE
        }
    }
}
finally {
    Pop-Location
}
