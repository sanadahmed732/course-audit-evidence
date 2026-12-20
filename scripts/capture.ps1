param(
  [string]$Clips = "CAP-01"
)

$ErrorActionPreference = 'Continue'
$ProgressPreference = 'SilentlyContinue'

$repoDir = $PWD.Path
$outDir = Join-Path $repoDir 'out'
New-Item -ItemType Directory -Force $outDir | Out-Null
Start-Transcript -Path (Join-Path $outDir 'capture.log') -Force | Out-Null

# ---------- display: force 1920x1080 ----------
$cs = [System.Text.Encoding]::UTF8.GetString([Convert]::FromBase64String($env:DISP_CS))
Add-Type -TypeDefinition $cs
"DISP_SET=" + [Disp]::SetMode(1920, 1080)
Start-Sleep -Seconds 2

Add-Type -AssemblyName System.Windows.Forms
[System.Windows.Forms.Screen]::AllScreens | ForEach-Object { "SCREEN=" + $_.Bounds.Width + "x" + $_.Bounds.Height }

# ---------- console look ----------
New-Item -Path 'HKCU:\Console' -Force | Out-Null
Set-ItemProperty 'HKCU:\Console' -Name FaceName -Value 'Consolas'
Set-ItemProperty 'HKCU:\Console' -Name FontFamily -Value 54 -Type DWord
Set-ItemProperty 'HKCU:\Console' -Name FontSize -Value 0x00180000 -Type DWord
Set-ItemProperty 'HKCU:\Console' -Name ScreenBufferSize -Value ((40 -shl 16) -bor 180) -Type DWord
Set-ItemProperty 'HKCU:\Console' -Name WindowSize -Value ((40 -shl 16) -bor 180) -Type DWord

# ---------- clean working folder ----------
$work = 'C:\course'
New-Item -ItemType Directory -Force $work | Out-Null
Set-Location $work

# ---------- host console window ----------
$hostProc = Start-Process powershell -ArgumentList '-NoLogo','-NoExit','-Command',"`$Host.UI.RawUI.WindowTitle='Course'; Set-Location '$work'; Clear-Host" -PassThru
Start-Sleep -Seconds 6
"HOST_PID=" + $hostProc.Id

$ws = New-Object -ComObject WScript.Shell
$ws.AppActivate($hostProc.Id) | Out-Null
Start-Sleep -Milliseconds 900
$ws.SendKeys('% x')
Start-Sleep -Seconds 2

function Send-Line {
  param([string]$text, [int]$pauseMs = 400)
  $esc = [regex]::Replace($text, '([+^%~(){}])', '{$1}')
  $ws.SendKeys($esc)
  Start-Sleep -Milliseconds $pauseMs
  $ws.SendKeys('{ENTER}')
}

$ffmpeg = Get-ChildItem -Path 'C:\ProgramData\chocolatey\lib' -Filter ffmpeg.exe -Recurse -ErrorAction SilentlyContinue | Select-Object -First 1 -ExpandProperty FullName
if (-not $ffmpeg) { $ffmpeg = (Get-Command ffmpeg -ErrorAction SilentlyContinue).Source }
"FFMPEG=$ffmpeg"

function Record-Clip {
  param([string]$id, [int]$seconds, [scriptblock]$actions)
  $file = Join-Path $outDir ("{0}.mp4" -f $id)
  $job = Start-Job -ScriptBlock {
    param($exe, $out, $secs)
    & $exe -hide_banner -y -f gdigrab -framerate 30 -i desktop -t $secs -pix_fmt yuv420p -c:v libx264 -preset veryfast -crf 20 $out 2>&1
  } -ArgumentList $ffmpeg, $file, $seconds
  Start-Sleep -Seconds 3
  & $actions
  Wait-Job $job -Timeout ($seconds + 30) | Out-Null
  Remove-Job $job -Force -ErrorAction SilentlyContinue
  if (Test-Path $file) {
    $sz = (Get-Item $file).Length
    "CLIP=$id BYTES=$sz"
    & $ffmpeg -hide_banner -y -i $file -vf "select=eq(n\,45)" -vframes 1 (Join-Path $outDir ("{0}-frame.png" -f $id)) 2>&1 | Select-Object -Last 1
  } else {
    "CLIP=$id MISSING"
  }
}

# ---------- CAP-01 ----------
if ($Clips -match 'CAP-01') {
  $ws.AppActivate($hostProc.Id) | Out-Null
  Start-Sleep -Milliseconds 700
  Record-Clip -id 'CAP-01' -seconds 22 -actions {
    Send-Line 'py --version'
    Start-Sleep -Seconds 3
    Send-Line 'py list --online 3.14'
    Start-Sleep -Seconds 10
    Start-Sleep -Seconds 4
  }
}

# ---------- evidence ----------
Get-ChildItem $outDir | ForEach-Object { "ARTIFACT=" + $_.Name + " " + $_.Length }

Stop-Process -Id $hostProc.Id -Force -ErrorAction SilentlyContinue
Stop-Transcript | Out-Null
