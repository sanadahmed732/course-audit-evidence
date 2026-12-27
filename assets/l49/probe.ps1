$ErrorActionPreference = 'Continue'
$o = [ordered]@{}
$o['install'] = ((& wsl.exe --install -d Ubuntu --no-launch) 2>&1) -join ' '
Start-Sleep 15
$o['apt'] = ((& wsl.exe -d Ubuntu -u root -- bash -c 'apt-get update -qq >/dev/null 2>&1; DEBIAN_FRONTEND=noninteractive apt-get install -y -qq docker.io >/dev/null 2>&1; service docker start >/dev/null 2>&1; sleep 10; docker info --format "{{.OSType}}"') 2>&1) -join ' '
# shim: a plain shell script named docker, no output of its own
New-Item -ItemType Directory -Force -Path 'C:\course\49\bin' | Out-Null
$shim = "#!/bin/sh`nexec /c/Windows/System32/wsl.exe -d Ubuntu -u root -- docker `"`$@`"`n"
[IO.File]::WriteAllText('C:\course\49\bin\docker', $shim, (New-Object Text.UTF8Encoding($false)))
$o['bashcanfindwsl'] = ((& 'C:\Program Files\Git\bin\bash.exe' -lc 'command -v wsl.exe; ls -l /c/Windows/System32/wsl.exe | cut -c1-40; /c/Windows/System32/wsl.exe -l -q' ) 2>&1) -join ' '
$o['shimver'] = ((& 'C:\Program Files\Git\bin\bash.exe' -lc 'chmod +x /c/course/49/bin/docker; export PATH=/c/course/49/bin:$PATH; command -v docker; docker --version' ) 2>&1) -join ' '
$o['shimps'] = ((& 'C:\Program Files\Git\bin\bash.exe' -lc 'export PATH=/c/course/49/bin:$PATH; cd /c/course/49/daily-job; docker ps' ) 2>&1) -join ' '
$o['shimrun'] = ((& 'C:\Program Files\Git\bin\bash.exe' -lc 'export PATH=/c/course/49/bin:$PATH; export MSYS_NO_PATHCONV=1; cd /c/course/49/daily-job; printf "print(\"Hello from Linux\")`n" > hello.py; docker run --rm python:3.14.11-slim python hello.py' ) 2>&1) -join ' '
$o['shimmount'] = ((& 'C:\Program Files\Git\bin\bash.exe' -lc 'export PATH=/c/course/49/bin:$PATH; export MSYS_NO_PATHCONV=1; cd /c/course/49/daily-job; docker run --rm -v ./:/app -w /app python:3.14.11-slim python hello.py' ) 2>&1) -join ' '
$path = Join-Path $env:GITHUB_WORKSPACE 'out/L1-REHEARSAL-timing.jsonl'
($o | ConvertTo-Json -Compress) | Set-Content -Encoding utf8 $path
exit 3
