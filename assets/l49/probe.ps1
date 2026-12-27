$ErrorActionPreference = 'Continue'
$o = [ordered]@{}
$o['step1_install'] = ((& wsl.exe --install -d Ubuntu --no-launch) 2>&1) -join ' '
Start-Sleep 20
$o['step2_list']    = ((& wsl.exe -l -q) 2>&1) -join ' '
$o['step3_ok']      = ((& wsl.exe -d Ubuntu -u root -- bash -c 'echo ok') 2>&1) -join ' '
$o['step4_apt']     = ((& wsl.exe -d Ubuntu -u root -- bash -c 'apt-get update -qq >/dev/null 2>&1; DEBIAN_FRONTEND=noninteractive apt-get install -y -qq docker.io 2>&1 | tail -3; command -v docker') 2>&1) -join ' '
$o['step5_svc']     = ((& wsl.exe -d Ubuntu -u root -- bash -c 'service docker start >/dev/null 2>&1; sleep 10; docker info --format "{{.OSType}}" 2>&1') 2>&1) -join ' '
$o['step6_ver']     = ((& wsl.exe -d Ubuntu -u root -- docker --version) 2>&1) -join ' '
$o['step7_py']      = ((& wsl.exe -d Ubuntu -u root -- docker run --rm python:3.14.11-slim python -V) 2>&1) -join ' '
$path = Join-Path $env:GITHUB_WORKSPACE 'out/L1-REHEARSAL-timing.jsonl'
($o | ConvertTo-Json -Compress) | Set-Content -Encoding utf8 $path
exit 3
