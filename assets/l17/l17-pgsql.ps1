# l17-pgsql.ps1 - make PostgreSQL usable for the lecture-17 captures, and never hang the job.
# The windows image ships PostgreSQL under C:\Program Files\PostgreSQL\<ver>\bin with a service
# (postgresql-x64-<ver>) that is often disabled. Start that service if it is there; otherwise
# make a private cluster with initdb. Every step prints a marker and every wait has a cap.
$ErrorActionPreference = 'Continue'
function Say($m) { Write-Output ("PGSQL18 " + $m); [Console]::Out.Flush() }
Say 'STEP=discover'
$root = 'C:\Program Files\PostgreSQL'
$bin = $null
if (Test-Path $root) {
  $cands = Get-ChildItem -Path $root -Directory |
    Where-Object { Test-Path (Join-Path $_.FullName 'bin\initdb.exe') } |
    Sort-Object { [double]($_.Name -replace '[^0-9.]', '') } -Descending
  if ($cands) { $bin = Join-Path $cands[0].FullName 'bin' }
}
if (-not $bin) { Say 'FAIL no PostgreSQL binaries under C:\Program Files\PostgreSQL'; exit 1 }
$ver = (& (Join-Path $bin 'psql.exe') --version).Trim()
Say ("FOUND bin=$bin version=$ver")
$env:Path = "$bin;$env:Path"
if ($env:GITHUB_ENV) { Add-Content -Path $env:GITHUB_ENV -Value ("PATH={0};{1}" -f $bin, $env:Path) }

# the lecture's pg.env names C:\Program Files\PostgreSQL\18\bin
$want = Join-Path $root '18'
if (-not (Test-Path $want)) {
  try { cmd /c mklink /J "$want" "$(Split-Path $bin -Parent)" | Out-Null; Say "JUNCTION $want" } catch { Say 'JUNCTION-FAILED' }
}

$svc = Get-Service -Name 'postgresql-x64-*' -ErrorAction SilentlyContinue | Select-Object -First 1
if ($svc) {
  Say ("STEP=service name=" + $svc.Name + " status=" + $svc.Status)
  try {
    & sc.exe config $svc.Name start= auto | Out-Null
    if ($svc.Status -ne 'Running') {
      $p = Start-Process -FilePath 'net.exe' -ArgumentList @('start', $svc.Name) -PassThru -NoNewWindow
      if (-not $p.WaitForExit(90000)) { Say 'SERVICE-START-TIMEOUT'; try { $p.Kill() } catch { } }
      else { Say ("SERVICE-START rc=" + $p.ExitCode) }
    }
  } catch { Say ("SERVICE-ERR " + $_.Exception.Message) }
} else { Say 'STEP=no-service' }

$env:PGPASSWORD = 'not-a-real-password'
$ok = $false
for ($i = 1; $i -le 6; $i++) {
  $out = & (Join-Path $bin 'psql.exe') -h 127.0.0.1 -U postgres -p 5432 -w -tAc 'SELECT 1' 2>&1
  if ($LASTEXITCODE -eq 0) { $ok = $true; Say ("SERVER-UP try=$i"); break }
  Say ("SERVER-WAIT try=$i " + ($out -join ' ').Trim())
  Start-Sleep -Seconds 5
}

if (-not $ok) {
  Say 'STEP=initdb'
  $data = 'C:\Users\runneradmin\pg17'
  $log = 'C:\Users\runneradmin\pg17.log'
  if (-not (Test-Path (Join-Path $data 'PG_VERSION'))) {
    $p = Start-Process -FilePath (Join-Path $bin 'initdb.exe') -ArgumentList @('-D', $data, '-U', 'postgres', '-A', 'trust', '-E', 'UTF8', '--locale=C') -PassThru -NoNewWindow -RedirectStandardOutput 'C:\Users\runneradmin\initdb.log' -RedirectStandardError 'C:\Users\runneradmin\initdb.err'
    if (-not $p.WaitForExit(180000)) { Say 'INITDB-TIMEOUT'; try { $p.Kill() } catch { }; exit 1 }
    Say ("INITDB rc=" + $p.ExitCode)
    if ($p.ExitCode -ne 0) { Get-Content 'C:\Users\runneradmin\initdb.err' -Tail 10 | ForEach-Object { Say ('  ' + $_) } }
  }
  $p = Start-Process -FilePath (Join-Path $bin 'pg_ctl.exe') -ArgumentList @('-D', $data, '-l', $log, '-o', '"-p 5432"', '-w', 'start') -PassThru -NoNewWindow
  if (-not $p.WaitForExit(120000)) { Say 'PGCTL-TIMEOUT'; try { $p.Kill() } catch { } }
  else { Say ("PGCTL rc=" + $p.ExitCode) }
  Start-Sleep -Seconds 3
  for ($i = 1; $i -le 6; $i++) {
    $out = & (Join-Path $bin 'psql.exe') -h 127.0.0.1 -U postgres -p 5432 -w -tAc 'SELECT 1' 2>&1
    if ($LASTEXITCODE -eq 0) { $ok = $true; Say ("SERVER-UP-OWN try=$i"); break }
    Start-Sleep -Seconds 5
  }
  if (-not $ok -and (Test-Path $log)) { Get-Content $log -Tail 15 | ForEach-Object { Say ('  log: ' + $_) } }
}

if (-not $ok) { Say 'FAIL no server on 5432'; exit 1 }
$v = (& (Join-Path $bin 'psql.exe') -h 127.0.0.1 -U postgres -p 5432 -w -tAc 'SELECT version()').Trim()
Say ("READY psql=`"$ver`" server=`"$v`"")
exit 0
