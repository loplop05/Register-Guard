param(
    [Parameter(Mandatory)]
    [ValidateSet('backend', 'frontend', 'verify')]
    [string]$Mode,
    [ValidateRange(1024,65535)]
    [int]$BackendPort = 8018,
    [ValidateRange(1024,65535)]
    [int]$FrontendPort = 4188,
    [string]$PythonPath = '',
    [string]$BackendEnvironment = '',
    [string]$EvaluatedIndex = '',
    [string]$ProjectIndex = '',
    [string]$ReferenceDirectory = '',
    [string]$DisplayManifest = '',
    [switch]$WithoutProjectInformation
)

$ErrorActionPreference = 'Stop'
$repo = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$workspace = Split-Path $repo
$private = Join-Path $env:LOCALAPPDATA 'RegisterGuard-Private-RAG-1797458080721'
$origin = "http://127.0.0.1:$FrontendPort"
if ($FrontendPort -eq $BackendPort) {
    throw 'The frontend and backend ports must differ.'
}

if ($Mode -eq 'verify') {
    Invoke-RestMethod "$origin/api/v1/health"
    Invoke-RestMethod "$origin/api/v1/advisor/readiness"
    return
}

$port = if ($Mode -eq 'backend') { $BackendPort } else { $FrontendPort }
if (Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue) {
    throw "Port $port is occupied. Choose another port or stop only your own RegisterGuard instance."
}

Push-Location $repo
try {
    if ($Mode -eq 'frontend') {
        if (!(Test-Path 'frontend/node_modules/vite/package.json' -PathType Leaf)) {
            throw 'Install the tracked frontend dependencies with npm ci --prefix frontend.'
        }
        $config = "frontend/vite.rg08.launch.$BackendPort.local.config.ts"
        $original = Get-Content -LiteralPath 'frontend/vite.config.ts' -Raw
        if (!$original.Contains('127.0.0.1:8000')) {
            throw 'The tracked Vite proxy target changed. Review it before generating a local config.'
        }
        $expected = $original.Replace('127.0.0.1:8000', "127.0.0.1:$BackendPort")
        if (!(Test-Path -LiteralPath $config)) {
            Set-Content -LiteralPath $config -Value $expected -Encoding utf8 -NoNewline
        } elseif ((Get-Content -LiteralPath $config -Raw) -cne $expected) {
            throw 'The existing local proxy config differs from the generated one. Choose another backend port.'
        }
        Set-Location frontend
        & node './node_modules/vite/bin/vite.js' --host 127.0.0.1 --port $FrontendPort --strictPort --config (Split-Path $config -Leaf)
        exit $LASTEXITCODE
    }

    if (!$PythonPath) { $PythonPath = Join-Path $workspace 'RegisterGuard-Runtime\Scripts\python.exe' }
    if (!$BackendEnvironment) { $BackendEnvironment = Join-Path $workspace 'RegisterGuard-Final-Local\.env' }
    if (!$EvaluatedIndex) {
        $EvaluatedIndex = Join-Path $workspace 'RG08_Backups\RG08_Full_Index_20261127_145013_381330\rg08_full_index.json'
    }
    if (!$ProjectIndex) { $ProjectIndex = Join-Path $private 'rg08-project-information-v2.json' }
    if (!$DisplayManifest) { $DisplayManifest = Join-Path $private 'local-display-manifest.json' }
    if ($ReferenceDirectory) {
        $env:RG08_PROJECT_REFERENCE_DIR = (Resolve-Path -LiteralPath $ReferenceDirectory).Path
    }

    $runtimePaths = @($PythonPath, $BackendEnvironment, $EvaluatedIndex)
    if (!$WithoutProjectInformation) { $runtimePaths += $ProjectIndex }
    foreach ($path in $runtimePaths) {
        if (!(Test-Path -LiteralPath $path -PathType Leaf)) {
            throw 'A required runtime file is missing. Check the supplied Python, environment and index paths.'
        }
    }
    $env:RG08_INDEX = (Resolve-Path -LiteralPath $EvaluatedIndex).Path
    $env:RG08_INDEX_VERSION = 'evaluated'
    @'
import os
from src.knowledge.rg08_api import INDEX_SHA256, matches_runtime_artifacts
raise SystemExit(0 if matches_runtime_artifacts(os.environ["RG08_INDEX"], INDEX_SHA256) else 1)
'@ | & $PythonPath -
    if ($LASTEXITCODE -ne 0) { throw 'The evaluated index or selector fingerprint does not match.' }
    if ($WithoutProjectInformation) {
        $env:RG08_PROJECT_INFORMATION_INDEX = 'disabled'
    } else {
        $env:RG08_PROJECT_INFORMATION_INDEX = (Resolve-Path -LiteralPath $ProjectIndex).Path
        $env:RG_ADVISOR_MESSAGING = 'local'
        @'
from pathlib import Path
from src.knowledge.rg08_project_information import configured_projection
raise SystemExit(0 if configured_projection(Path.cwd()) else 1)
'@ | & $PythonPath -
        if ($LASTEXITCODE -ne 0) { throw 'The local project projection failed source or permission verification.' }
    }
    if (Test-Path -LiteralPath $DisplayManifest -PathType Leaf) {
        $env:RG08_LOCAL_DISPLAY_MANIFEST = (Resolve-Path -LiteralPath $DisplayManifest).Path
    }
    $env:RG_ADVISOR_MESSAGING = 'local'
    $env:RG_ADVISOR_ORIGIN = $origin
    & $PythonPath -m uvicorn src.api.app:app --host 127.0.0.1 --port $BackendPort --env-file $BackendEnvironment --no-proxy-headers --no-access-log
    exit $LASTEXITCODE
} finally {
    Pop-Location
}
