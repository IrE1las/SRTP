function Get-SrtpServiceProcess([int]$ServiceId) {
    if ($ServiceId -gt 0) {
        Get-CimInstance Win32_Process -Filter "ProcessId = $ServiceId"
    }
}

function Get-SrtpLoopbackBindResult([int]$Port) {
    $probe = [Net.Sockets.TcpListener]::new([Net.IPAddress]::Loopback, $Port)
    try {
        $probe.ExclusiveAddressUse = $true
        $probe.Start()
        return [Net.Sockets.SocketError]::Success
    } catch [Net.Sockets.SocketException] {
        return $_.Exception.SocketErrorCode
    } finally {
        $probe.Stop()
    }
}

function Find-SrtpAlternateBackendPort([int]$FrontendPort) {
    foreach ($candidate in @(8080) + (18000..18009)) {
        if ($candidate -ne $FrontendPort -and
            (Get-SrtpLoopbackBindResult $candidate) -eq [Net.Sockets.SocketError]::Success) {
            return $candidate
        }
    }
    throw 'Windows blocks the default backend port and no fallback port was available. Set -BackendPort to a free loopback port.'
}

function Test-SrtpService($ProcessInfo, [string]$Name, [string]$ProjectRoot) {
    if (-not $ProcessInfo -or -not $ProcessInfo.CommandLine) { return $false }
    if ($Name -eq 'backend') {
        return $ProcessInfo.ExecutablePath -eq (Join-Path $ProjectRoot '.runtime\venv\Scripts\python.exe') -and
            $ProcessInfo.CommandLine -like '*-m uvicorn main:app*'
    }
    $vitePath = Join-Path $ProjectRoot 'framework\frontend\node_modules\vite\bin\vite.js'
    return $ProcessInfo.Name -eq 'node.exe' -and
        $ProcessInfo.CommandLine.IndexOf($vitePath, [StringComparison]::OrdinalIgnoreCase) -ge 0
}

function New-SrtpServiceIdentity($ProcessInfo) {
    return @{ pid = [int]$ProcessInfo.ProcessId; created = $ProcessInfo.CreationDate.ToUniversalTime().Ticks.ToString() }
}

function Stop-SrtpService($Identity, [string]$Name, [string]$ProjectRoot) {
    if (-not $Identity) { return }
    $serviceId = if ($Identity.pid) { [int]$Identity.pid } else { [int]$Identity }
    $info = Get-SrtpServiceProcess $serviceId
    if (-not $info) { return }
    if (-not (Test-SrtpService $info $Name $ProjectRoot) -or
        ($Identity.created -and $Identity.created -ne (New-SrtpServiceIdentity $info).created)) {
        throw "Saved process $serviceId no longer belongs to this project."
    }
    if ($Name -eq 'backend') {
        Get-CimInstance Win32_Process -Filter "ParentProcessId = $serviceId" |
            Where-Object { $_.CommandLine -like '*-m uvicorn main:app*' -and $_.CreationDate -ge $info.CreationDate } |
            ForEach-Object { Stop-Process -Id $_.ProcessId -ErrorAction SilentlyContinue }
    }
    Stop-Process -Id $serviceId -ErrorAction SilentlyContinue
    Write-Output "Stopped $Name ($serviceId)"
}

function Enter-SrtpServiceLock([string]$RuntimeDirectory) {
    New-Item -ItemType Directory -Path $RuntimeDirectory -Force | Out-Null
    return [IO.File]::Open((Join-Path $RuntimeDirectory 'services.lock'), 'OpenOrCreate', 'ReadWrite', 'None')
}
