# Resolve the current stable sqlite-tools build for Windows x64 from sqlite.org's
# own download page, unpack it into a fixed folder, and print what was used.
# Nothing is guessed and no version is written in advance: the page carries a
# machine-readable product table for exactly this.
$ErrorActionPreference = 'Stop'
$page = Invoke-WebRequest -UseBasicParsing -Uri 'https://www.sqlite.org/download.html'
$lines = $page.Content -split "`n"
$row = $null
foreach ($l in $lines) {
    if ($l -match '^PRODUCT,VERSION') { continue }
    if ($l -match '^PRODUCT,') {
        $f = $l.Split(',')
        if ($f[2] -match 'sqlite-tools-win-x64-.*\.zip$') { $row = $f; break }
    }
}
if (-not $row) { Write-Host 'SQLITE RESOLVE FAILED: no win-x64 tools row on the page'; exit 1 }
$version = $row[1]; $rel = $row[2]; $size = $row[3]; $sha3 = $row[4]
$url = 'https://www.sqlite.org/' + $rel
Write-Host ("SQLITE RESOLVED version=" + $version + " url=" + $url + " bytes=" + $size + " sha3=" + $sha3)
$zip = Join-Path $env:TEMP ($rel -replace '.*/','')
Invoke-WebRequest -UseBasicParsing -Uri $url -OutFile $zip
Write-Host ("SQLITE DOWNLOADED " + $zip + " size=" + (Get-Item $zip).Length)
$dest = 'C:\tools\sqlite'
if (Test-Path $dest) { Remove-Item -Recurse -Force $dest }
New-Item -ItemType Directory -Path $dest | Out-Null
Expand-Archive -Path $zip -DestinationPath $dest -Force
$exe = Get-ChildItem -Recurse -Path $dest -Filter 'sqlite3.exe' | Select-Object -First 1
if (-not $exe) { Write-Host 'SQLITE UNPACK FAILED: sqlite3.exe not found'; exit 1 }
$bin = $exe.DirectoryName
Write-Host ("SQLITE BIN " + $bin)
"$bin" | Out-File -Encoding ascii -NoNewline (Join-Path $env:GITHUB_ENV 'SQLITE_BIN')
Write-Host 'SQLITE OK'
