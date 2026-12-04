$ErrorActionPreference = 'Stop'
$projectRoot = $PSScriptRoot
$runtimeDir = Join-Path $projectRoot '.runtime'
$record = Join-Path $runtimeDir 'services.json'
. (Join-Path $projectRoot 'tools\local_services.ps1')
$serviceLock = Enter-SrtpServiceLock $runtimeDir
try {
    if (-not (Test-Path -LiteralPath $record)) { Write-Output 'No saved services.'; return }
    $services = Get-Content -LiteralPath $record -Raw | ConvertFrom-Json
    $failures = @()
    foreach ($name in @('frontend','backend')) {
        try { Stop-SrtpService $services.$name $name $projectRoot }
        catch { $failures += $_.Exception.Message }
    }
    if ($failures) { throw ($failures -join ' ') }
} finally {
    $serviceLock.Dispose()
}
