$ErrorActionPreference = 'Continue'
$o = [ordered]@{}
$o['install'] = ((& wsl.exe --install -d Ubuntu --no-launch) 2>&1) -join ' '
Start-Sleep 15
$o['apt'] = ((& wsl.exe -d Ubuntu -u root -- bash -c 'apt-get update -qq >/dev/null 2>&1; DEBIAN_FRONTEND=noninteractive apt-get install -y -qq docker.io >/dev/null 2>&1; service docker start >/dev/null 2>&1; sleep 10; docker info --format "{{.OSType}}"') 2>&1) -join ' '
$shim = "#!/bin/sh`nexec /c/Windows/System32/wsl.exe -d Ubuntu -u root -- docker `"`$@`"`n"
$enc = New-Object Text.UTF8Encoding($false)
New-Item -ItemType Directory -Force -Path 'C:\course\49\bin' | Out-Null
[IO.File]::WriteAllText('C:\course\49\bin\docker', $shim, $enc)
try { [IO.File]::WriteAllText('C:\Program Files\Git\usr\bin\docker', $shim, $enc); $o['gitusrbin']='written' } catch { $o['gitusrbin']='ERR ' + $_.Exception.Message }
try { [IO.File]::WriteAllText('C:\Program Files\Git\mingw64\bin\docker', $shim, $enc); $o['mingwbin']='written' } catch { $o['mingwbin']='ERR ' + $_.Exception.Message }
try {
  $u = [Environment]::GetEnvironmentVariable('PATH','User')
  if ($u -notlike '*course\49\bin*') { [Environment]::SetEnvironmentVariable('PATH', 'C:\course\49\bin;' + $u, 'User') }
  $o['userpath']='set'
} catch { $o['userpath']='ERR ' + $_.Exception.Message }
$out = 'C:\course\49\fresh.txt'
Remove-Item $out -ErrorAction SilentlyContinue
$p = Start-Process -FilePath 'C:\Program Files\Git\bin\bash.exe' -ArgumentList '-lc','command -v docker; docker --version; echo PATH=$PATH' -UseNewEnvironment -Wait -PassThru -RedirectStandardOutput $out -RedirectStandardError 'C:\course\49\fresh.err'
$o['fresh_rc'] = $p.ExitCode
$o['fresh_out'] = ((Get-Content $out -ErrorAction SilentlyContinue) -join ' | ')
$o['fresh_err'] = ((Get-Content 'C:\course\49\fresh.err' -ErrorAction SilentlyContinue) -join ' | ')
$path = Join-Path $env:GITHUB_WORKSPACE 'out/L1-REHEARSAL-timing.jsonl'
($o | ConvertTo-Json -Compress) | Set-Content -Encoding utf8 $path
exit 3
