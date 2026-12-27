$ErrorActionPreference = 'Continue'
$o = [ordered]@{}
$o['wsl']      = ((& wsl.exe -d Ubuntu -u root -- bash -c 'echo ok') 2>&1) -join ' '
$o['dockerbin']= ((& wsl.exe -d Ubuntu -u root -- bash -c 'command -v docker || echo MISSING') 2>&1) -join ' '
$o['apt']      = ((& wsl.exe -d Ubuntu -u root -- bash -c 'command -v docker >/dev/null || (apt-get update -qq; DEBIAN_FRONTEND=noninteractive apt-get install -y -qq docker.io 2>&1 | tail -3)') 2>&1) -join ' '
$o['svc']      = ((& wsl.exe -d Ubuntu -u root -- bash -c 'service docker start >/dev/null 2>&1; sleep 8; docker info --format "{{.OSType}}" 2>&1') 2>&1) -join ' '
$o['ver']      = ((& wsl.exe -d Ubuntu -u root -- docker --version) 2>&1) -join ' '
$o['py']       = ((& wsl.exe -d Ubuntu -u root -- docker run --rm python:3.14.11-slim python -V) 2>&1) -join ' '
$path = Join-Path $env:GITHUB_WORKSPACE 'out/L1-REHEARSAL-timing.jsonl'
($o | ConvertTo-Json -Compress) | Set-Content -Encoding utf8 $path
exit 3
