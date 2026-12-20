param(
  [string]$Clips = "CAP-00"
)

$ErrorActionPreference = 'Continue'
$ProgressPreference = 'SilentlyContinue'

$repoDir = $PWD.Path
$outDir = Join-Path $repoDir 'out'
New-Item -ItemType Directory -Force $outDir | Out-Null
Start-Transcript -Path (Join-Path $outDir 'capture.log') -Force | Out-Null

$cs = [System.Text.Encoding]::UTF8.GetString([Convert]::FromBase64String($env:DISP_CS))
Add-Type -TypeDefinition $cs
"DISP_SET=" + [Disp]::SetMode(1920, 1080)
Start-Sleep -Seconds 2
Add-Type -AssemblyName System.Windows.Forms
[System.Windows.Forms.Screen]::AllScreens | ForEach-Object { "SCREEN=" + $_.Bounds.Width + "x" + $_.Bounds.Height }

New-Item -Path 'HKCU:\Console' -Force | Out-Null
Set-ItemProperty 'HKCU:\Console' -Name FaceName -Value 'Consolas'
Set-ItemProperty 'HKCU:\Console' -Name FontFamily -Value 54 -Type DWord
Set-ItemProperty 'HKCU:\Console' -Name FontSize -Value 0x00180000 -Type DWord
Set-ItemProperty 'HKCU:\Console' -Name ScreenBufferSize -Value ((40 -shl 16) -bor 180) -Type DWord
Set-ItemProperty 'HKCU:\Console' -Name WindowSize -Value ((40 -shl 16) -bor 180) -Type DWord

$work = 'C:\course'
New-Item -ItemType Directory -Force $work | Out-Null
Set-Location $work

$hostProc = Start-Process powershell -ArgumentList '-NoLogo','-NoExit','-Command',"`$Host.UI.RawUI.WindowTitle='Course'; Set-Location '$work'; Clear-Host" -PassThru -WindowStyle Maximized
Start-Sleep -Seconds 7
"HOST_PID=" + $hostProc.Id

$ws = New-Object -ComObject WScript.Shell
$ws.AppActivate($hostProc.Id) | Out-Null
Start-Sleep -Milliseconds 900

function Send-Line {
  param([string]$text, [int]$pauseMs = 500)
  $esc = [regex]::Replace($text, '([+^%~(){}])', '{$1}')
  $ws.SendKeys($esc)
  Start-Sleep -Milliseconds $pauseMs
  $ws.SendKeys('{ENTER}')
}

function Wait-Until {
  param([scriptblock]$cond, [int]$timeoutSec = 180, [int]$intervalMs = 1500)
  $deadline = (Get-Date).AddSeconds($timeoutSec)
  while ((Get-Date) -lt $deadline) {
    if (& $cond) { return $true }
    Start-Sleep -Milliseconds $intervalMs
  }
  return $false
}

$ffmpeg = Get-ChildItem -Path 'C:\ProgramData\chocolatey\lib' -Filter ffmpeg.exe -Recurse -ErrorAction SilentlyContinue | Select-Object -First 1 -ExpandProperty FullName
if (-not $ffmpeg) { $ffmpeg = (Get-Command ffmpeg -ErrorAction SilentlyContinue).Source }
"FFMPEG=$ffmpeg"

function Start-Rec {
  param([string]$file)
  $psi = New-Object System.Diagnostics.ProcessStartInfo
  $psi.FileName = $ffmpeg
  $psi.Arguments = "-hide_banner -y -f gdigrab -framerate 30 -i desktop -pix_fmt yuv420p -c:v libx264 -preset veryfast -crf 20 `"$file`""
  $psi.UseShellExecute = $false
  $psi.RedirectStandardInput = $true
  $psi.RedirectStandardError = $true
  $psi.RedirectStandardOutput = $true
  $p = [System.Diagnostics.Process]::Start($psi)
  return $p
}

function Stop-Rec {
  param($p, [string]$file, [string]$id)
  try { $p.StandardInput.WriteLine('q') } catch {}
  if (-not $p.WaitForExit(30000)) { try { $p.Kill() } catch {} }
  if (Test-Path $file) {
    "CLIP=$id BYTES=" + (Get-Item $file).Length
    & $ffmpeg -hide_banner -y -i $file -vf "select=eq(n\,60)" -vframes 1 (Join-Path $outDir ("{0}-frame.png" -f $id)) 2>&1 | Select-Object -Last 1
  } else {
    "CLIP=$id MISSING"
  }
}

# ---------------- CAP-00 ----------------
if ($Clips -match 'CAP-00') {
  $file = Join-Path $outDir 'CAP-00.mp4'
  Remove-Item (Join-Path $work 'pymanager.msix') -ErrorAction SilentlyContinue
  $ws.AppActivate($hostProc.Id) | Out-Null
  Start-Sleep -Milliseconds 800
  $rec = Start-Rec -file $file
  Start-Sleep -Seconds 3
  Send-Line 'Invoke-WebRequest https://www.python.org/ftp/python/pymanager/python-manager-26.5.msix -OutFile pymanager.msix' -pauseMs 900
  $ok = Wait-Until { (Test-Path (Join-Path $work 'pymanager.msix')) -and ((Get-Item (Join-Path $work 'pymanager.msix')).Length -gt 1000000) } -timeoutSec 240
  "DOWNLOAD_OK=$ok"
  Start-Sleep -Seconds 2
  Send-Line 'Add-AppxPackage .\pymanager.msix'
  $installed = Wait-Until { (Get-AppxPackage -Name '*PythonInstallManager*' -ErrorAction SilentlyContinue) -ne $null } -timeoutSec 180
  "INSTALL_OK=$installed"
  Start-Sleep -Seconds 2
  Send-Line '$env:Path = [Environment]::GetEnvironmentVariable(''Path'',''Machine'') + '';'' + [Environment]::GetEnvironmentVariable(''Path'',''User'')' -pauseMs 900
  Start-Sleep -Seconds 2
  Send-Line 'py --version'
  Start-Sleep -Seconds 6
  Stop-Rec -p $rec -file $file -id 'CAP-00'
}

Get-ChildItem $outDir | ForEach-Object { "ARTIFACT=" + $_.Name + " " + $_.Length }

Stop-Process -Id $hostProc.Id -Force -ErrorAction SilentlyContinue
Stop-Transcript | Out-Null
