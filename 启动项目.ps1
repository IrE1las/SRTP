param(
    [switch]$NoBrowser,
    [ValidateRange(1,65535)][int]$BackendPort = 8000,
    [ValidateRange(1,65535)][int]$FrontendPort = 5173
)
$ErrorActionPreference = 'Stop'
$projectRoot = $PSScriptRoot
$runtimeDir = Join-Path $projectRoot '.runtime'
$backendDir = Join-Path $projectRoot 'framework\backend'
$frontendDir = Join-Path $projectRoot 'framework\frontend'
$pythonExe = Join-Path $runtimeDir 'venv\Scripts\python.exe'
$backendPortExplicit = $PSBoundParameters.ContainsKey('BackendPort')
. (Join-Path $projectRoot 'tools\local_services.ps1')
if ($backendPortExplicit -and $BackendPort -eq $FrontendPort) { throw 'Backend and frontend ports must differ.' }
$serviceLock = Enter-SrtpServiceLock $runtimeDir
try {
$record = Join-Path $runtimeDir 'services.json'
if (Test-Path -LiteralPath $record) {
    $previous = Get-Content -LiteralPath $record -Raw | ConvertFrom-Json
    if ($previous.backendPort) {
        foreach ($name in @('backend','frontend')) {
            $identity = $previous.$name
            $processInfo = Get-SrtpServiceProcess $identity.pid
            if ((Test-SrtpService $processInfo $name $projectRoot) -and
                (New-SrtpServiceIdentity $processInfo).created -eq $identity.created) {
                if (-not $backendPortExplicit -and $previous.frontendPort -eq $FrontendPort) {
                    $BackendPort = $previous.backendPort
                }
                if ($previous.backendPort -ne $BackendPort -or $previous.frontendPort -ne $FrontendPort) {
                    throw 'Stop the existing project services before selecting different ports.'
                }
                break
            }
        }
    }
}

function Test-PythonBase([string[]]$base) {
    try {
        $null = & @base -c 'import sys; raise SystemExit(0 if sys.version_info >= (3,12) else 1)' 2>$null
        return ($LASTEXITCODE -eq 0)
    } catch { return $false }
}

# Locate Python 3.12+: prefer python.exe on PATH, then versions from the py launcher.
if (-not (Test-Path -LiteralPath $pythonExe)) {
    $pythonBase = @()
    $py = Get-Command python.exe -ErrorAction SilentlyContinue
    if ($py -and (Test-PythonBase @($py.Source))) { $pythonBase = @($py.Source) }
    if ($pythonBase.Count -eq 0) {
        $launcher = Get-Command py.exe -ErrorAction SilentlyContinue
        if ($launcher) {
            foreach ($ver in @('-3.12','-3.13','-3.14','-3')) {
                if (Test-PythonBase @($launcher.Source, $ver)) { $pythonBase = @($launcher.Source, $ver); break }
            }
        }
    }
    if ($pythonBase.Count -eq 0) { throw 'Python 3.12 or newer was not found. Install it from https://www.python.org/downloads/ and try again.' }
    Write-Host '[launch] First run: creating project virtual environment .runtime\venv ...'
    New-Item -ItemType Directory -Path $runtimeDir -Force | Out-Null
    & @pythonBase -m venv (Join-Path $runtimeDir 'venv')
    if (-not (Test-Path -LiteralPath $pythonExe)) { throw 'Virtual environment creation failed.' }
}

# Backend dependencies are (re)installed when the lock file changes.
$lockFile = Join-Path $backendDir 'requirements.lock.txt'
$lockHash = (Get-FileHash -Algorithm SHA256 $lockFile).Hash
$depMarker = Join-Path $runtimeDir 'requirements.sha256'
if (-not (Test-Path -LiteralPath $depMarker) -or ((Get-Content -LiteralPath $depMarker -Raw).Trim() -ne $lockHash)) {
    Write-Host '[launch] Installing backend dependencies (first run or lock file updated) ...'
    & $pythonExe -m pip install --disable-pip-version-check -r $lockFile
    if ($LASTEXITCODE -ne 0) { throw 'Backend dependency installation failed. Check your network and try again.' }
    $lockHash | Set-Content -LiteralPath $depMarker -Encoding ascii
}

# Local .env: copy from the template on first run and generate a machine-local SECRET_KEY.
$envFile = Join-Path $backendDir '.env'
if (-not (Test-Path -LiteralPath $envFile)) {
    Write-Host '[launch] First run: creating local .env from template ...'
    Copy-Item -LiteralPath (Join-Path $backendDir '.env.example') -Destination $envFile
}
$envText = Get-Content -LiteralPath $envFile -Raw
if ($envText -notmatch '(?m)^SECRET_KEY=\S+$' -or $envText -match 'SECRET_KEY=replace-with-a-new-random-secret-before-running') {
    $random = -join ((1..64) | ForEach-Object { '{0:x}' -f (Get-Random -Maximum 16) })
    if ($envText -match '(?m)^SECRET_KEY=') {
        $envText = [regex]::Replace($envText, '(?m)^SECRET_KEY=.*$', "SECRET_KEY=$random")
    } else {
        $envText = $envText.TrimEnd() + "`r`nSECRET_KEY=$random`r`n"
    }
    [System.IO.File]::WriteAllText($envFile, $envText, (New-Object System.Text.UTF8Encoding($false)))
    Write-Host '[launch] Generated a machine-local random SECRET_KEY.'
}

$nodeExe = (Get-Command node.exe -ErrorAction Stop).Source
$vitePath = Join-Path $frontendDir 'node_modules\vite\bin\vite.js'
$frontendHash = (Get-FileHash -Algorithm SHA256 (Join-Path $frontendDir 'package-lock.json')).Hash
$frontendMarker = Join-Path $runtimeDir 'frontend.sha256'
if (-not (Test-Path -LiteralPath $vitePath) -or -not (Test-Path -LiteralPath $frontendMarker) -or
    (Get-Content -LiteralPath $frontendMarker -Raw).Trim() -ne $frontendHash) {
    if (Get-NetTCPConnection -State Listen -LocalPort $FrontendPort -ErrorAction SilentlyContinue) {
        throw 'Stop the frontend before updating its dependencies, then retry.'
    }
    Write-Host '[launch] Installing frontend dependencies (first run or lock file updated) ...'
    $npmExe = (Get-Command npm.cmd -ErrorAction Stop).Source
    & $npmExe --prefix $frontendDir ci
    if ($LASTEXITCODE -ne 0) { throw 'Frontend dependency installation failed. Check your network and try again.' }
    $frontendHash | Set-Content -LiteralPath $frontendMarker -Encoding ascii
}

New-Item -ItemType Directory -Path (Join-Path $runtimeDir 'tmp') -Force | Out-Null
$env:TEMP = Join-Path $runtimeDir 'tmp'
$env:TMP = $env:TEMP
$env:PYTHONDONTWRITEBYTECODE = '1'
$env:DATABASE_URL = 'sqlite:///' + (Join-Path $backendDir 'railway.db').Replace('\','/')

function Get-ProjectListener($Port, $Name) {
    $listener = Get-NetTCPConnection -State Listen -LocalPort $Port -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($listener) {
        $processInfo = Get-SrtpServiceProcess $listener.OwningProcess
        if (Test-SrtpService $processInfo $Name $projectRoot) { return $processInfo }
        if ($Name -eq 'backend' -and $processInfo.CommandLine -like '*-m uvicorn main:app*') {
            $parentInfo = Get-SrtpServiceProcess $processInfo.ParentProcessId
            if ((Test-SrtpService $parentInfo $Name $projectRoot) -and $parentInfo.CreationDate -le $processInfo.CreationDate) {
                return $parentInfo
            }
        }
        throw "Port $Port is used by another process."
    }
}

function Start-ProjectService($Port, $Executable, $Arguments, $Directory, $Name, $Url) {
    $info = Get-ProjectListener $Port $Name
    if ($info) {
        $identity = New-SrtpServiceIdentity $info
    } else {
        $process = Start-Process -FilePath $Executable -ArgumentList $Arguments -WorkingDirectory $Directory -WindowStyle Hidden -PassThru -RedirectStandardOutput (Join-Path $runtimeDir "$Name.log") -RedirectStandardError (Join-Path $runtimeDir "$Name.error.log")
        $info = Get-SrtpServiceProcess $process.Id
        if (-not (Test-SrtpService $info $Name $projectRoot)) {
            if (-not $process.HasExited) { $process.Kill() }
            throw "Could not identify the new $Name process."
        }
        $identity = New-SrtpServiceIdentity $info
        $started[$Name] = $identity
    }
    $ready = $false
    for ($attempt=0; $attempt -lt 30; $attempt++) {
        $listener = Get-ProjectListener $Port $Name
        if ($listener -and (New-SrtpServiceIdentity $listener).created -eq $identity.created -and
            $listener.ProcessId -eq $identity.pid) {
            try {
                $response = Invoke-WebRequest -Uri $Url -UseBasicParsing -TimeoutSec 2
                if ($response.StatusCode -eq 200) { $ready = $true; break }
            } catch {}
        }
        Start-Sleep -Milliseconds 500
    }
    if (-not $ready) { throw "Service did not become ready: $Url. Inspect .runtime logs." }
    return $identity
}

$started = @{}
try {
    $null = Get-ProjectListener $FrontendPort 'frontend'
    if ($BackendPort -eq $FrontendPort) {
        $BackendPort = Find-SrtpAlternateBackendPort $FrontendPort
    } elseif (-not (Get-ProjectListener $BackendPort 'backend')) {
        $bindResult = Get-SrtpLoopbackBindResult $BackendPort
        if ($bindResult -eq [Net.Sockets.SocketError]::AccessDenied -and -not $backendPortExplicit) {
            $reservedPort = $BackendPort
            $BackendPort = Find-SrtpAlternateBackendPort $FrontendPort
            Write-Host "[launch] Windows denied access to backend port $reservedPort; using $BackendPort."
        } elseif ($bindResult -ne [Net.Sockets.SocketError]::Success) {
            throw "Cannot bind backend port ${BackendPort}: $bindResult."
        }
    }
    $env:SRTP_LOCAL_BACKEND_PORT = [string]$BackendPort
    $frontendUrl = "http://127.0.0.1:$FrontendPort"
    $backendUrl = "http://127.0.0.1:$BackendPort"
    $backend = Start-ProjectService $BackendPort $pythonExe "-m uvicorn main:app --host 127.0.0.1 --port $BackendPort" $backendDir 'backend' "$backendUrl/api/health"
    $frontend = Start-ProjectService $FrontendPort $nodeExe ('"' + $vitePath + '" --host 127.0.0.1 --port ' + $FrontendPort + ' --strictPort') $frontendDir 'frontend' "$frontendUrl/"
    Write-Host '[launch] Checking local teaching data ...'
    & $pythonExe (Join-Path $backendDir 'scripts\seed_local_data.py')
    if ($LASTEXITCODE -ne 0) { throw 'Local data bootstrap failed. Inspect .runtime logs.' }
    $temporary = Join-Path $runtimeDir 'services.json.tmp'
    @{ backend=$backend; frontend=$frontend; backendPort=$BackendPort; frontendPort=$FrontendPort } |
        ConvertTo-Json | Set-Content -LiteralPath $temporary -Encoding utf8
    if (Test-Path -LiteralPath $record) { [IO.File]::Replace($temporary, $record, [NullString]::Value) }
    else { [IO.File]::Move($temporary, $record) }
} catch {
    foreach ($name in @('frontend','backend')) {
        try { Stop-SrtpService $started[$name] $name $projectRoot } catch { Write-Warning $_.Exception.Message }
    }
    throw
}
} finally {
    $serviceLock.Dispose()
}

if (-not $NoBrowser) {
    $edgeCandidates = @(
        'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',
        'C:\Program Files\Microsoft\Edge\Application\msedge.exe'
    )
    $edgeExe = $edgeCandidates | Where-Object { Test-Path -LiteralPath $_ } | Select-Object -First 1
    if ($edgeExe) {
        $profile = Join-Path $runtimeDir 'browser-profile'
        Start-Process -FilePath $edgeExe -ArgumentList ('--user-data-dir="' + $profile + '" --no-first-run --new-window ' + $frontendUrl + '/admin')
    } else {
        Write-Host 'Edge was not found; opening the default browser instead.'
        Start-Process "$frontendUrl/admin"
    }
}
Write-Host ''
Write-Host 'SRTP started. Open in your browser:'
Write-Host "  Web page:  $frontendUrl/"
Write-Host "  Admin:     $frontendUrl/admin"
Write-Host "  API docs:  $backendUrl/docs"
Write-Host '  Account:   admin / 00000000'
Write-Host ''
