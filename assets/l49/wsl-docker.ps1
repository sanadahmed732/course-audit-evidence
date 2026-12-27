# Prepares a real Linux container engine for the take, with the on-screen command
# staying `docker ...`: Ubuntu in WSL2 runs docker.io, and a shim named docker on
# PATH forwards to it. The shim prints nothing of its own.
$ErrorActionPreference = 'Continue'
$null = (& wsl.exe --install -d Ubuntu --no-launch) 2>&1
Start-Sleep 15
$null = (& wsl.exe -d Ubuntu -u root -- bash -c 'apt-get update -qq >/dev/null 2>&1; DEBIAN_FRONTEND=noninteractive apt-get install -y -qq docker.io >/dev/null 2>&1; service docker start >/dev/null 2>&1; sleep 10; docker pull python:3.14.11-slim >/dev/null 2>&1; docker info --format "{{.OSType}}"') 2>&1
$shim = "#!/bin/sh`nexec /c/Windows/System32/wsl.exe -d Ubuntu -u root -- docker `"`$@`"`n"
$enc = New-Object Text.UTF8Encoding($false)
New-Item -ItemType Directory -Force -Path 'C:\course\49\bin' | Out-Null
[IO.File]::WriteAllText('C:\course\49\bin\docker', $shim, $enc)
foreach ($p in @('C:\Program Files\Git\usr\bin\docker', 'C:\Program Files\Git\mingw64\bin\docker')) {
  try { [IO.File]::WriteAllText($p, $shim, $enc) } catch { }
}
try {
  $u = [Environment]::GetEnvironmentVariable('PATH', 'User')
  if ($u -notlike '*course\49\bin*') { [Environment]::SetEnvironmentVariable('PATH', 'C:\course\49\bin;' + $u, 'User') }
  $m = [Environment]::GetEnvironmentVariable('PATH', 'Machine')
  if ($m -notlike '*course\49\bin*') { [Environment]::SetEnvironmentVariable('PATH', 'C:\course\49\bin;' + $m, 'Machine') }
} catch { }
exit 0
