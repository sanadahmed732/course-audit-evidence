# get-pgsql.ps1 - install the official PostgreSQL Windows binaries zip so `psql` exists.
#
# Source of the link: https://www.enterprisedb.com/download-postgresql-binaries
#   ("Download PostgreSQL Binaries", the page postgresql.org links to for Windows binaries).
# Resolved on 2026-12-13 from that page's rendered link list:
#   newest entry            = "Binaries from installer Version 19.0"
#   Windows x86-64 link     = https://sbp.enterprisedb.com/getfile.jsp?fileid=1260821
#   checksum link           = https://get.enterprisedb.com/postgresql/postgresql-19.0-4-windows-x64-binaries.zip.sha256
# The page's download links are opaque getfile.jsp ids, so the id above cannot be derived from
# a version string. If the page moves to a newer version, re-read the href next to the newest
# "Windows x86-64" image and update $zipUrl and $shaUrl together, then update this comment.
# No package manager, no admin installer, no mirror.
$ErrorActionPreference = 'Stop'
$page   = 'https://www.enterprisedb.com/download-postgresql-binaries'
$zipUrl = 'https://sbp.enterprisedb.com/getfile.jsp?fileid=1260821'
$shaUrl = 'https://get.enterprisedb.com/postgresql/postgresql-19.0-4-windows-x64-binaries.zip.sha256'
$dest   = 'C:\tools'
$zip    = Join-Path $env:TEMP 'pgsql-binaries.zip'

New-Item -ItemType Directory -Force -Path $dest | Out-Null
Invoke-WebRequest -Uri $zipUrl -OutFile $zip -UseBasicParsing
$bytes = (Get-Item $zip).Length
$sha   = (Get-FileHash -Algorithm SHA256 -Path $zip).Hash.ToLower()
$expected = ''
try {
  $expected = (((Invoke-WebRequest -Uri $shaUrl -UseBasicParsing).Content) -split '\s+')[0].Trim().ToLower()
} catch {
  Write-Output "PGSQL WARN checksum page not fetched: $($_.Exception.Message)"
}
if ($expected -and $expected -ne $sha) { throw "checksum mismatch: page says $expected, file is $sha" }

Expand-Archive -Path $zip -DestinationPath $dest -Force
$bin = Join-Path $dest 'pgsql\bin'
if (-not (Test-Path (Join-Path $bin 'psql.exe'))) { throw "psql.exe not found under $bin after expanding $zip" }
$env:Path = "$bin;$env:Path"
if ($env:GITHUB_ENV) { Add-Content -Path $env:GITHUB_ENV -Value ("PATH={0};{1}" -f $bin, $env:Path) }

$v = (& (Join-Path $bin 'psql.exe') --version).Trim()
Write-Output "PGSQL RESOLVED page_version=19.0 psql=`"$v`" url=$zipUrl bytes=$bytes sha256=$sha page=$page"
