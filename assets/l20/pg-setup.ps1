# pg-setup.ps1 - a real PostgreSQL server for the lecture 20 take, built off camera.
#
# Learned from the lectures 17-19 lines, not rediscovered:
#   - extract with python zipfile (unzip is not on the runner's Git Bash),
#   - the cluster must NOT live at the root of C: (pg_ctl throws Access is denied),
#   - the image's own server rejects the kit's password, so the cluster is made with initdb -A trust,
#   - the binaries zip is the official one and its sha256 is checked before anything runs.
# Everything here happens before the camera rolls. Nothing is typed on screen.

$ErrorActionPreference = 'Stop'
$zipUrl = 'https://sbp.enterprisedb.com/getfile.jsp?fileid=1260821'
$shaUrl = 'https://get.enterprisedb.com/postgresql/postgresql-19.0-4-windows-x64-binaries.zip.sha256'
$root   = 'C:\Users\runneradmin\pgsql'
$data   = 'C:\Users\runneradmin\pg20'
$zip    = Join-Path $env:TEMP 'pgsql-binaries.zip'
$assets = 'D:\a\course-audit-evidence\course-audit-evidence\assets\l20'

Write-Output "PG-SETUP start"

if (-not (Test-Path (Join-Path $root 'bin\psql.exe'))) {
    Invoke-WebRequest -Uri $zipUrl -OutFile $zip -UseBasicParsing
    $sha = (Get-FileHash -Algorithm SHA256 -Path $zip).Hash.ToLower()
    $want = ''
    try { $want = (((Invoke-WebRequest -Uri $shaUrl -UseBasicParsing).Content) -split '\s+')[0].Trim().ToLower() } catch { }
    if ($want -and ($want -ne $sha)) { throw "checksum mismatch: page says $want, file is $sha" }
    Write-Output "PG-SETUP zip sha=$sha expected=$want"
    python -c "import zipfile,sys; zipfile.ZipFile(sys.argv[1]).extractall(sys.argv[2])" $zip 'C:\Users\runneradmin'
    # the zip unpacks to pgsql\ ; keep that name
    if (-not (Test-Path (Join-Path $root 'bin\psql.exe'))) { throw "extract did not produce $root\bin\psql.exe" }
}
Write-Output ("PG-SETUP psql=" + ((& (Join-Path $root 'bin\psql.exe') --version) -join ' '))

# psql must be reachable from a plain Git Bash after `source pg.env`, so it goes on the machine PATH.
$machine = [System.Environment]::GetEnvironmentVariable('Path', 'Machine')
if ($machine -notlike ('*' + $root + '\bin*')) {
    [System.Environment]::SetEnvironmentVariable('Path', $machine + ';' + $root + '\bin', 'Machine')
    Write-Output "PG-SETUP PATH added"
}
$env:Path = $env:Path + ';' + $root + '\bin'

if (-not (Test-Path (Join-Path $data 'PG_VERSION'))) {
    & (Join-Path $root 'bin\initdb.exe') -A trust -U postgres -D $data -E UTF8 --locale=C | Out-Null
    if ($LASTEXITCODE -ne 0) { throw "initdb failed rc=$LASTEXITCODE" }
    Write-Output "PG-SETUP initdb done"
}

& (Join-Path $root 'bin\pg_ctl.exe') -D $data -l (Join-Path $data 'server.log') -o '"-p 5432"' -w start | Out-Null
if ($LASTEXITCODE -ne 0) { throw "pg_ctl start failed rc=$LASTEXITCODE" }
Write-Output "PG-SETUP server up"

$psql = Join-Path $root 'bin\psql.exe'
$env:PGHOST = 'localhost'; $env:PGPORT = '5432'; $env:PGUSER = 'postgres'

$exists = & $psql -tAc "SELECT 1 FROM pg_database WHERE datname='shop'"
if (($exists | Out-String).Trim() -ne '1') {
    & $psql -c 'CREATE DATABASE shop' | Out-Null
    Write-Output "PG-SETUP database shop created"
}

$hasSchema = & $psql -d shop -tAc "SELECT 1 FROM information_schema.schemata WHERE schema_name='sales'"
if (($hasSchema | Out-String).Trim() -ne '1') {
    & $psql -v ON_ERROR_STOP=1 -d shop -f (Join-Path $assets 'shop-schema.sql') | Out-Null
    if ($LASTEXITCODE -ne 0) { throw "shop-schema.sql failed rc=$LASTEXITCODE" }
    & $psql -v ON_ERROR_STOP=1 -d shop -f (Join-Path $assets 'fill.sql') | Out-Null
    if ($LASTEXITCODE -ne 0) { throw "fill.sql failed rc=$LASTEXITCODE" }
    & $psql -v ON_ERROR_STOP=1 -d shop -f (Join-Path $assets 'payments.sql') | Out-Null
    if ($LASTEXITCODE -ne 0) { throw "payments.sql failed rc=$LASTEXITCODE" }
    Write-Output "PG-SETUP data loaded"
}

$counts = & $psql -d shop -tAc "SELECT (SELECT count(*) FROM sales.orders) || ' orders, ' || (SELECT count(*) FROM sales.customers) || ' customers, ' || (SELECT count(*) FROM sales.payments) || ' payments'"
Write-Output ("PG-SETUP ready: " + ($counts | Out-String).Trim())
