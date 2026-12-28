# l17-pgsql.ps1 - bring up a PostgreSQL server for the lecture-17 captures.
# The GitHub windows image already ships PostgreSQL under C:\Program Files\PostgreSQL\<ver>\bin,
# so nothing is downloaded: its initdb makes a fresh cluster under the runner's home with trust
# auth, pg_ctl starts it on 5432, and the bin directory goes on PATH for every shell.
$ErrorActionPreference = 'Stop'

$root = 'C:\Program Files\PostgreSQL'
$bin = $null
if (Test-Path $root) {
  $cands = Get-ChildItem -Path $root -Directory |
    Where-Object { Test-Path (Join-Path $_.FullName 'bin\initdb.exe') } |
    Sort-Object { [double]($_.Name -replace '[^0-9.]', '') } -Descending
  if ($cands) { $bin = Join-Path $cands[0].FullName 'bin' }
}
if (-not $bin) { throw "no PostgreSQL with bin\initdb.exe found under $root" }
$ver = (& (Join-Path $bin 'psql.exe') --version).Trim()
Write-Output "PGSQL18 source=$bin version=$ver"

# the lecture's pg.env names C:\Program Files\PostgreSQL\18\bin, so make that path real
$want = Join-Path $root '18'
if (-not (Test-Path $want)) {
  $src = Split-Path $bin -Parent
  try { cmd /c mklink /J "$want" "$src" | Out-Null; Write-Output "PGSQL18 junction $want -> $src" }
  catch { Write-Output "PGSQL18 junction failed: $($_.Exception.Message)" }
}

$data = 'C:\Users\runneradmin\pg17'
$log = 'C:\Users\runneradmin\pg17.log'
if (-not (Test-Path (Join-Path $data 'PG_VERSION'))) {
  & (Join-Path $bin 'initdb.exe') -D $data -U postgres -A trust -E UTF8 --locale=C | Out-Null
  if ($LASTEXITCODE -ne 0) { throw "initdb failed rc=$LASTEXITCODE" }
}
& (Join-Path $bin 'pg_ctl.exe') -D $data -l $log -o '-p 5432' -w start
if ($LASTEXITCODE -ne 0) {
  Write-Output 'PGSQL18 server.log:'
  if (Test-Path $log) { Get-Content $log -Tail 20 | ForEach-Object { Write-Output ("  " + $_) } }
  throw "pg_ctl start failed rc=$LASTEXITCODE"
}
$env:Path = "$bin;$env:Path"
if ($env:GITHUB_ENV) { Add-Content -Path $env:GITHUB_ENV -Value ("PATH={0};{1}" -f $bin, $env:Path) }
$v = (& (Join-Path $bin 'psql.exe') -h localhost -U postgres -p 5432 -tAc 'SELECT version()').Trim()
Write-Output "PGSQL18 ready psql=`"$ver`" server=`"$v`" port=5432 data=$data"
