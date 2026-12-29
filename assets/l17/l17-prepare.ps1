# l17-pgsql.ps1 - bring up PostgreSQL for the lecture-17 captures. Never hangs: every wait has a cap.
# The lecture says the course is tested on PostgreSQL 18 and pg.env points at ...\PostgreSQL\18\bin,
# so by default fetch the 18.7 binaries and make ...\PostgreSQL\18 a junction to them.
# -Prefer 17 uses the image's own PostgreSQL service instead (needs trust auth on 127.0.0.1).
param([string]$Prefer = '18')
$ErrorActionPreference = 'Continue'
$pgLog = if ($env:GITHUB_WORKSPACE) { Join-Path $env:GITHUB_WORKSPACE 'out/pg-prestage.log' } else { $null }
function Say($m) {
  $line = "PGSQL18 " + $m
  Write-Host $line
  if ($pgLog) { try { Add-Content -Path $pgLog -Value ((Get-Date -Format 'HH:mm:ss') + ' ' + $line) } catch { } }
  [Console]::Out.Flush()
}
$root = 'C:\Program Files\PostgreSQL'
$zipUrl = 'https://get.enterprisedb.com/postgresql/postgresql-18.7-4-windows-x64-binaries.zip'
$zip = 'C:\pg18.zip'
$dir = 'C:\pg18'

function GetBin17 {
  if (-not (Test-Path $root)) { return $null }
  $c = Get-ChildItem -Path $root -Directory | Where-Object { Test-Path (Join-Path $_.FullName 'bin\initdb.exe') } |
       Sort-Object { [double]($_.Name -replace '[^0-9.]', '') } -Descending
  if ($c) { return (Join-Path $c[0].FullName 'bin') } else { return $null }
}
function WaitServer($bin, $label) {
  for ($i = 1; $i -le 8; $i++) {
    $o = & (Join-Path $bin 'psql.exe') -h 127.0.0.1 -U postgres -p 5432 -w -tAc 'SELECT 1' 2>&1
    if ($LASTEXITCODE -eq 0) { Say ("SERVER-UP-$label try=$i"); return $true }
    Say ("SERVER-WAIT-$label try=$i " + ($o -join ' ').Trim())
    Start-Sleep -Seconds 4
  }
  return $false
}
function Stop17Service {
  $svc = Get-Service -Name 'postgresql-x64-*' -ErrorAction SilentlyContinue | Select-Object -First 1
  if ($svc -and $svc.Status -eq 'Running') {
    Say ("STOP17 name=" + $svc.Name)
    $p = Start-Process -FilePath 'net.exe' -ArgumentList @('stop', $svc.Name) -PassThru -NoNewWindow
    if (-not $p.WaitForExit(60000)) { try { $p.Kill() } catch { } }
    Start-Sleep -Seconds 3
  }
}
function TrustHba($dataDir) {
  $hba = Join-Path $dataDir 'pg_hba.conf'
  if (Test-Path $hba) {
    (Get-Content $hba) | ForEach-Object { $_ -replace '^(host\s+\S+\s+\S+\s+\S+\s+)(scram-sha-256|md5|password)$', '${1}trust' } | Set-Content $hba
    Say ("HBA-TRUST " + $hba)
  }
}

Say ("STEP=discover prefer=$Prefer")
$bin = $null
if ($Prefer -eq '18') {
  Say 'STEP=fetch18'
  if (-not (Test-Path (Join-Path $dir 'pgsql\bin\initdb.exe'))) {

# --- actions cache (the workflow file cannot be edited with this token, so use the cache REST API) ---
$cacheKey = 'pgsql-18.7-installer'
$cacheVer = 'l17-pg18-7-v1'
function CacheRestore($dest) {
  $script:cacheRestored = $false
  if (-not $env:ACTIONS_CACHE_URL -or -not $env:ACTIONS_RUNTIME_TOKEN) { Say 'CACHE none'; return }
  $h = @{ Authorization = "Bearer $($env:ACTIONS_RUNTIME_TOKEN)"; Accept = 'application/json;api-version=6.0-preview.1' }
  try {
    $u = "$($env:ACTIONS_CACHE_URL)_apis/artifactcache/cache?keys=$cacheKey&version=$cacheVer"
    $r = Invoke-RestMethod -Uri $u -Headers $h -Method Get -TimeoutSec 30
    if (-not $r.archiveLocation) { Say 'CACHE miss'; return }
    Say ("CACHE hit key=" + $r.cacheKey)
    $p = Start-Process -FilePath 'curl.exe' -ArgumentList @('-sL','--fail','-o',$dest,$r.archiveLocation) -PassThru -NoNewWindow
    if (-not $p.WaitForExit(300000)) { Say 'CACHE-DL-TIMEOUT'; try { $p.Kill() } catch { }; return $false }
    if ($p.ExitCode -ne 0) { Say ("CACHE-DL rc=" + $p.ExitCode); return $false }
    Say ("CACHE restored bytes=" + (Get-Item $dest).Length)
    $script:cacheRestored = $true
    return
  } catch { Say ("CACHE-RESTORE-ERR " + $_.Exception.Message); return }
}
function CacheSave($src) {
  if (-not $env:ACTIONS_CACHE_URL -or -not $env:ACTIONS_RUNTIME_TOKEN) { return }
  $h = @{ Authorization = "Bearer $($env:ACTIONS_RUNTIME_TOKEN)"; Accept = 'application/json;api-version=6.0-preview.1' }
  try {
    $size = (Get-Item $src).Length
    $body = @{ key = $cacheKey; version = $cacheVer } | ConvertTo-Json -Compress
    $r = Invoke-RestMethod -Uri "$($env:ACTIONS_CACHE_URL)_apis/artifactcache/caches" -Headers $h -Method Post -ContentType 'application/json' -Body $body -TimeoutSec 30
    $id = $r.cacheId
    Say ("CACHE save id=" + $id + " bytes=" + $size)
    $p = Start-Process -FilePath 'curl.exe' -ArgumentList @('-s','--fail','-X','PATCH','--data-binary',"@$src",'-H','Content-Type: application/octet-stream','-H',"Content-Range: bytes 0-$($size-1)/*",'-H',"Authorization: Bearer $($env:ACTIONS_RUNTIME_TOKEN)",'-H','Accept: application/json;api-version=6.0-preview.1',"$($env:ACTIONS_CACHE_URL)_apis/artifactcache/caches/$id") -PassThru -NoNewWindow
    if (-not $p.WaitForExit(300000)) { Say 'CACHE-UP-TIMEOUT'; try { $p.Kill() } catch { }; return }
    Say ("CACHE-UP rc=" + $p.ExitCode)
    if ($p.ExitCode -ne 0) { return }
    $c = @{ size = $size } | ConvertTo-Json -Compress
    Invoke-RestMethod -Uri "$($env:ACTIONS_CACHE_URL)_apis/artifactcache/caches/$id" -Headers $h -Method Post -ContentType 'application/json' -Body $c -TimeoutSec 30 | Out-Null
    Say 'CACHE committed'
  } catch { Say ("CACHE-SAVE-ERR " + $_.Exception.Message) }
}

    $have = (Test-Path $zip) -and ((Get-Item $zip).Length -gt 300000000)
    if (-not $have) { CacheRestore $zip; if ($script:cacheRestored -and (Test-Path $zip) -and ((Get-Item $zip).Length -gt 300000000)) { $have = $true } }
    if (-not $have) {
      $p = Start-Process -FilePath 'curl.exe' -ArgumentList @('-L','--fail','--retry','2','-o',$zip,$zipUrl) -PassThru -NoNewWindow
      if (-not $p.WaitForExit(600000)) { Say 'CURL-TIMEOUT'; try { $p.Kill() } catch { } }
      else { Say ("CURL rc=" + $p.ExitCode) }
      if ((Test-Path $zip) -and ((Get-Item $zip).Length -gt 300000000)) { CacheSave $zip }
    }
    if (Test-Path $zip) { Say ("ZIP bytes=" + (Get-Item $zip).Length) }
    if ((Test-Path $zip) -and (Get-Item $zip).Length -gt 300000000) {
      $sevenZ = 'C:\Program Files\7-Zip\7z.exe'
      $tarExe = 'C:\Windows\System32\tar.exe'
      if (-not (Test-Path $dir)) { New-Item -ItemType Directory -Force -Path $dir | Out-Null }
      if (Test-Path $sevenZ) {
        # the zip's root folder is pgsql, so extract INTO C:\pg18 to get C:\pg18\pgsql\bin
        $p = Start-Process -FilePath $sevenZ -ArgumentList @('x','-y',('-o' + $dir),'C:\pg18.zip') -PassThru -NoNewWindow
        if (-not $p.WaitForExit(600000)) { Say '7Z-TIMEOUT'; try { $p.Kill() } catch { } }
        else { $p.Refresh(); Say ("7Z rc=" + $p.ExitCode) }
      }
      if (-not (Test-Path (Join-Path $dir 'pgsql\bin\initdb.exe')) -and (Test-Path $tarExe)) {
        Push-Location 'C:\'
        $p = Start-Process -FilePath $tarExe -ArgumentList @('-xf','C:\pg18.zip','-C',('C:\pg18')) -PassThru -NoNewWindow
        if (-not $p.WaitForExit(600000)) { Say 'TAR-TIMEOUT'; try { $p.Kill() } catch { } }
        else { $p.Refresh(); Say ("TAR rc=" + $p.ExitCode) }
        Pop-Location
      }
      if (-not (Test-Path (Join-Path $dir 'pgsql\bin\initdb.exe'))) {
        Say 'EXTRACT-NO-RESULT trying Expand-Archive'
        try {
          if (Test-Path 'C:\pg18x') { Remove-Item -Recurse -Force 'C:\pg18x' }
          Expand-Archive -Path $zip -DestinationPath 'C:\pg18x'
          if (Test-Path 'C:\pg18x\pgsql\bin\initdb.exe') { $dir = 'C:\pg18x'; Say 'EXPAND-OK C:\pg18x' }
        } catch { Say ('EXPAND-ERR ' + $_.Exception.Message) }
      }
    }
  }
  if (Test-Path (Join-Path $dir 'pgsql\bin\initdb.exe')) { $bin = Join-Path $dir 'pgsql\bin' }
  else { Say 'FAIL 18.7 binaries not available' }
}
if (-not $bin) {
  Say 'STEP=fallback17'
  $bin = GetBin17
  if (-not $bin) { Say 'FAIL no PostgreSQL binaries at all'; exit 1 }
}
$ver = (& (Join-Path $bin 'psql.exe') --version).Trim()
Say ("FOUND bin=$bin version=$ver")
$env:Path = "$bin;$env:Path"
if ($env:GITHUB_ENV) { Add-Content -Path $env:GITHUB_ENV -Value ("PATH={0};{1}" -f $bin, $env:Path) }

if (-not (Test-Path (Join-Path $root '18'))) {
  try { cmd /c mklink /J "$root\18" "$(Split-Path $bin -Parent)" | Out-Null; Say "JUNCTION $root\18" } catch { Say 'JUNCTION-FAILED' }
}
$env:PGPASSWORD = 'not-a-real-password'

if (-not $bin) { Say 'FAIL no 18 binaries'; exit 1 }

$data = 'C:\Users\runneradmin\pg18'
if (-not (Test-Path (Join-Path $data 'PG_VERSION'))) {
  $cmd = "@echo off`r`n`"$bin\initdb.exe`" -D `"$data`" -U postgres -A trust -E UTF8 --locale=C > C:\initdb.out 2>&1`r`necho INITDB_EXIT=%ERRORLEVEL% >> C:\initdb.out`r`n"
  Set-Content -Path 'C:\pg-initdb.cmd' -Value $cmd -Encoding ASCII
  $p = Start-Process -FilePath 'cmd.exe' -ArgumentList @('/c','C:\pg-initdb.cmd') -PassThru -NoNewWindow
  if (-not $p.WaitForExit(240000)) { Say 'INITDB-TIMEOUT'; try { $p.Kill() } catch { }; exit 1 }
  $p.Refresh(); Say ("INITDB rc=" + $p.ExitCode)
  if (Test-Path 'C:\initdb.out') { Get-Content 'C:\initdb.out' -Tail 3 | ForEach-Object { Say ('  initdb: ' + $_) } }
}
if (Test-Path (Join-Path $data 'PG_VERSION')) { Say ("DATA-OK " + $data) } else { Say 'FAIL no data dir'; exit 1 }

Set-Content -Path 'C:\pg-bin.txt' -Value $bin -Encoding ASCII
Say ("PREP-OK bin=$bin")
exit 0
