$ErrorActionPreference = 'Continue'
$o = @()
$o += 'WSL=' + ((& wsl.exe -d Ubuntu -u root -- bash -c 'echo ok') 2>&1)
$o += 'DOCKERBIN=' + ((& wsl.exe -d Ubuntu -u root -- bash -c 'command -v docker || echo MISSING') 2>&1)
$o += 'APT=' + ((& wsl.exe -d Ubuntu -u root -- bash -c 'command -v docker >/dev/null || (apt-get update -qq; DEBIAN_FRONTEND=noninteractive apt-get install -y -qq docker.io 2>&1 | tail -2)') 2>&1)
$o += 'SVC=' + ((& wsl.exe -d Ubuntu -u root -- bash -c 'service docker start >/dev/null 2>&1; sleep 8; docker info --format "{{.OSType}}" 2>&1') 2>&1)
$o += 'VER=' + ((& wsl.exe -d Ubuntu -u root -- docker --version) 2>&1)
$o += 'PY=' + ((& wsl.exe -d Ubuntu -u root -- docker run --rm python:3.14.11-slim python -V) 2>&1)
Write-Output ($o -join ' || ')
exit 3
