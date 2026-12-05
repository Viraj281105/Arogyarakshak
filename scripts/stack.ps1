<#
.SYNOPSIS
  Run the full local ArogyaRakshak stack (app, monitoring, hub) as one Compose project.
.EXAMPLE
  .\scripts\stack.ps1 up          # build and start
  .\scripts\stack.ps1 up -Demo    # also demo mode; needs CLINICAL_GOVERNANCE_ADMIN_KEY
  .\scripts\stack.ps1 down        # stop and remove containers; data volumes are kept
#>
param(
    [Parameter(Position = 0)]
    [ValidateSet('up', 'down', 'status', 'logs')]
    [string]$Action = 'up',
    [switch]$Demo
)

$files = @('-f', 'docker-compose.yml', '-f', 'docker-compose.observability.yml', '-f', 'docker-compose.stack.yml')
if ($Demo) { $files += @('-f', 'docker-compose.demo.yml') }

Push-Location (Split-Path $PSScriptRoot -Parent)
try {
    switch ($Action) {
        'up' {
            docker compose @files up -d --build --remove-orphans
            if ($LASTEXITCODE -eq 0) { Write-Host 'Hub: http://localhost:47103' }
        }
        'down' { docker compose @files down --remove-orphans }
        'status' { docker compose @files ps }
        'logs' { docker compose @files logs --tail 100 -f }
    }
    $code = $LASTEXITCODE
}
finally { Pop-Location }
exit $code
