# l17-pgsql.ps1 - install the official PostgreSQL 18.7 Windows binaries where the lecture's
# pg.env expects them, then create the data directory and start the server on 5432.
# The film types `source pg.env`, whose PATH line names C:\Program Files\PostgreSQL\18\bin,
# so the binaries must live exactly there for the captured commands to work.
$ErrorActionPreference = 'Stop'
$zipUrl = 'https://sbp.enterprisedb.com/getfile.jsp?fileid=1260824'   # -> postgresql-18.7-4-windows-x64-binaries.zip
$shaUrl = 'https://get.enterprisedb.com/postgresql/postgresql-18.7-4-windows-x64-binaries.zip.sha256'
$prefix = 'C:\Program Files\PostgreSQL\18'
$zip = Join-Path $env:TEMP 'pg18.zip'

New-Item -ItemType Directory -Force -Path $prefix | Out-Null
Invoke-WebRequest -Uri $zipUrl -OutFile $zip -UseBasicParsing
$fs = [System.IO.File]::OpenRead($zip)
try { $h = [System.Security.Cryptography.SHA256]::Create().ComputeHash($fs) } finally { $fs.Close() }
$sha = (($h | ForEach-Object { $_.ToString('x2') }) -join '')
$expected = (((Invoke-WebRequest -Uri $shaUrl -UseBasicParsing).Content) -split '\s+')[0].Trim().ToLower()
if ($expected -ne $sha) { throw "checksum mismatch: page says $expected, file is $sha" }
Write-Output ("PGSQL18 zip bytes=" + (Get-Item $zip).Length)
# Expand-Archive throws MethodException on this archive under Windows PowerShell 5.1;
# the bsdtar that ships with Windows handles the same zip.
& tar.exe -xf $zip -C $prefix
if ($LASTEXITCODE -ne 0) { throw "tar failed extracting $zip (rc=$LASTEXITCODE)" }
$bin = Join-Path $prefix 'pgsql\bin'
if (-not (Test-Path (Join-Path $bin 'psql.exe'))) { throw "psql.exe not found under $bin" }
# the archive expands to <prefix>\pgsql\*; the lecture's PATH expects <prefix>\bin
Get-ChildItem -Path (Join-Path $prefix 'pgsql') -Force | Move-Item -Destination $prefix -Force
Remove-Item -Path (Join-Path $prefix 'pgsql') -Recurse -Force -ErrorAction SilentlyContinue
$bin = Join-Path $prefix 'bin'
$env:Path = "$bin;$env:Path"
if ($env:GITHUB_ENV) { Add-Content -Path $env:GITHUB_ENV -Value ("PATH={0};{1}" -f $bin, $env:Path) }

$data = Join-Path $prefix 'data'
$pw = Join-Path $env:TEMP 'pgpw.txt'
Set-Content -Path $pw -Value 'not-a-real-password' -NoNewline
if (-not (Test-Path (Join-Path $data 'PG_VERSION'))) {
  & (Join-Path $bin 'initdb.exe') -D $data -U postgres -A scram-sha-256 --pwfile=$pw -E UTF8 --locale=C | Out-Null
}
$env:PGPASSWORD = 'not-a-real-password'
& (Join-Path $bin 'pg_ctl.exe') -D $data -l (Join-Path $prefix 'server.log') -o '-p 5432' -w start
if ($LASTEXITCODE -ne 0) {
  Write-Output 'PGSQL18 server.log:'
  Get-Content (Join-Path $prefix 'server.log') -Tail 20 | ForEach-Object { Write-Output ("  " + $_) }
  throw "pg_ctl start failed rc=$LASTEXITCODE"
}
$v = (& (Join-Path $bin 'psql.exe') -h localhost -U postgres -p 5432 -tAc 'SELECT version()').Trim()
$pv = (& (Join-Path $bin 'psql.exe') --version).Trim()
Write-Output "PGSQL18 prefix=$prefix psql=`"$pv`" server=`"$v`""
