# get-pgsql18.ps1 - install the official PostgreSQL 18.7 Windows binaries zip so `psql` and the server exist.
#
# Source of the link: https://www.enterprisedb.com/download-postgresql-binaries
#   ("Download PostgreSQL Binaries", the page postgresql.org links to for Windows binaries).
# Resolved on 2026-12-28 from that page's rendered link list:
#   newest entry            = "Binaries from installer Version 18.7"
#   Windows x86-64 link     = https://sbp.enterprisedb.com/getfile.jsp?fileid=1260725
#                             (302 -> https://get.enterprisedb.com/postgresql/postgresql-18.7-2-windows-x64-binaries.zip)
#   checksum link           = https://get.enterprisedb.com/postgresql/postgresql-18.7-2-windows-x64-binaries.zip.sha256
# 18.7 is pinned on purpose: lecture eighteen's check prints `SHOW server_version`, and the kit's
# screen says PostgreSQL 18.7. A different server version would film a different number.
# The page's download links are opaque getfile.jsp ids, so the id above cannot be derived from a
# version string. If the page moves to a newer version, re-read the href next to the newest
# "Windows x86-64" image and update $zipUrl and $shaUrl together, then update this comment.
# No package manager, no admin installer, no mirror.
$ErrorActionPreference = 'Stop'
$zipUrl = 'https://sbp.enterprisedb.com/getfile.jsp?fileid=1260725'
$shaUrl = 'https://get.enterprisedb.com/postgresql/postgresql-18.7-2-windows-x64-binaries.zip.sha256'
$dest   = 'C:\Program Files\PostgreSQL\18'
$zip    = Join-Path $env:TEMP 'pgsql18-binaries.zip'

New-Item -ItemType Directory -Force -Path $dest | Out-Null
Invoke-WebRequest -Uri $zipUrl -OutFile $zip -UseBasicParsing
$bytes = (Get-Item $zip).Length
$sha   = (Get-FileHash -Algorithm SHA256 -Path $zip).Hash.ToLower()
$expected = ''
try {
  $expected = (((Invoke-WebRequest -Uri $shaUrl -UseBasicParsing).Content) -split '\s+')[0].Trim().ToLower()
} catch {
  Write-Output "PGSQL18 WARN checksum page not fetched: $($_.Exception.Message)"
}
if ($expected -and $expected -ne $sha) { throw "checksum mismatch: page says $expected, file is $sha" }

$tmp = Join-Path $env:TEMP 'pgsql18-expand'
if (Test-Path $tmp) { Remove-Item -Recurse -Force $tmp }
Expand-Archive -Path $zip -DestinationPath $tmp -Force
Copy-Item -Path (Join-Path $tmp 'pgsql\*') -Destination $dest -Recurse -Force
$bin = Join-Path $dest 'bin'
if (-not (Test-Path (Join-Path $bin 'psql.exe'))) { throw "psql.exe not found under $bin after expanding $zip" }
if ($env:GITHUB_PATH) { Add-Content -Path $env:GITHUB_PATH -Value $bin }
$env:Path = "$bin;$env:Path"

$v = (& (Join-Path $bin 'psql.exe') --version).Trim()
Write-Output "PGSQL18 RESOLVED page_version=18.7 psql=`"$v`" url=$zipUrl bytes=$bytes sha256=$sha"
