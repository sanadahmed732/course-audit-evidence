param([string]$Clips = 'CAP-03')

$ErrorActionPreference = 'Continue'
$ProgressPreference = 'SilentlyContinue'

$repoDir = $PWD.Path
$outDir  = Join-Path $repoDir 'out'
New-Item -ItemType Directory -Force $outDir | Out-Null
Start-Transcript -Path (Join-Path $outDir 'capture.log') -Force | Out-Null

# ---------- display 1920x1080 ----------
$cs = [System.Text.Encoding]::UTF8.GetString([Convert]::FromBase64String($env:DISP_CS))
Add-Type -TypeDefinition $cs
"DISP_SET=" + [Disp]::SetMode(1920, 1080)
Start-Sleep -Seconds 2
Add-Type -AssemblyName System.Windows.Forms
[System.Windows.Forms.Screen]::AllScreens | ForEach-Object { "SCREEN=" + $_.Bounds.Width + "x" + $_.Bounds.Height }

# ---------- identical wallpaper on every machine ----------
Add-Type -AssemblyName System.Drawing
$wp = Join-Path $env:TEMP 'wallpaper.png'
$bmp = New-Object System.Drawing.Bitmap 1920, 1080
$g = [System.Drawing.Graphics]::FromImage($bmp)
$g.Clear([System.Drawing.Color]::FromArgb(24, 26, 30))
$g.Dispose()
$bmp.Save($wp, [System.Drawing.Imaging.ImageFormat]::Png)
$bmp.Dispose()
Set-ItemProperty 'HKCU:\Control Panel\Desktop' -Name WallPaper -Value $wp
Set-ItemProperty 'HKCU:\Control Panel\Desktop' -Name WallpaperStyle -Value '2'
Set-ItemProperty 'HKCU:\Control Panel\Desktop' -Name TileWallpaper -Value '0'
Add-Type -TypeDefinition 'using System.Runtime.InteropServices; public class SPI { [DllImport("user32.dll", CharSet=CharSet.Auto)] public static extern int SystemParametersInfo(int a,int b,string c,int d); }'
[SPI]::SystemParametersInfo(20, 0, $wp, 3) | Out-Null

# ---------- identical console look ----------
foreach ($k in @('HKCU:\Console', 'HKCU:\Console\powershell.exe')) {
  New-Item -Path $k -Force | Out-Null
  Set-ItemProperty $k -Name FaceName -Value 'Consolas'
  Set-ItemProperty $k -Name FontFamily -Value 54 -Type DWord
  Set-ItemProperty $k -Name FontSize -Value 0x00180000 -Type DWord
  Set-ItemProperty $k -Name FontWeight -Value 400 -Type DWord
  Set-ItemProperty $k -Name ScreenBufferSize -Value ((300 -shl 16) -bor 180) -Type DWord
  Set-ItemProperty $k -Name ColorTable00 -Value 0x00000000 -Type DWord
  Set-ItemProperty $k -Name ColorTable07 -Value 0x00C0C0C0 -Type DWord
  Set-ItemProperty $k -Name ScreenColors -Value 0x00000007 -Type DWord
  Set-ItemProperty $k -Name PopupColors -Value 0x000000F5 -Type DWord
}

# ---------- project folder that the plan names ----------
$proj = 'C:\Users\Ahmed\data-engineering-course'
New-Item -ItemType Directory -Force $proj | Out-Null

# ---------- real python 3.14.11 in a normal user location ----------
$pyDir = 'C:\Users\Ahmed\AppData\Local\Programs\Python\Python314'
$pyExe = Join-Path $pyDir 'python.exe'
if (-not (Test-Path $pyExe)) {
  $inst = Join-Path $env:TEMP 'py-setup.exe'
  Invoke-WebRequest 'https://www.python.org/ftp/python/3.14.11/python-3.14.11-amd64.exe' -OutFile $inst
  "SETUP_BYTES=" + (Get-Item $inst).Length
  $p = Start-Process $inst -ArgumentList '/quiet','InstallAllUsers=0',"TargetDir=$pyDir",'Include_pip=1','Include_launcher=0','Include_test=0','Include_doc=0','Shortcuts=0','PrependPath=0' -Wait -PassThru
  "PY_INSTALL_EXIT=" + $p.ExitCode
}
"PY_PRESENT=" + (Test-Path $pyExe)
if (Test-Path $pyExe) { "PY_VERSION=" + (& $pyExe --version 2>&1) }

# ---------- clean PATH handed to the filmed window ----------
$cleanPath = @(
  'C:\Windows\system32',
  'C:\Windows',
  'C:\Windows\System32\Wbem',
  'C:\Windows\System32\WindowsPowerShell\v1.0',
  'C:\Program Files\Git\cmd',
  $pyDir,
  (Join-Path $pyDir 'Scripts')
) -join ';'
"PATH_LEAK_CHECK=" + ($cleanPath -match 'D:\\a|hostedtoolcache|course-audit')

# ---------- hello.py used by later clips ----------
$found = Join-Path $proj '01-foundations'
New-Item -ItemType Directory -Force $found | Out-Null
$hello = Join-Path $found 'hello.py'
$lines = @('print("مرحبا من ملف بايثون")', 'print("hello from a python file")')
[System.IO.File]::WriteAllText($hello, ($lines -join "`n") + "`n", (New-Object System.Text.UTF8Encoding($false)))
"HELLO_BYTES=" + (Get-Item $hello).Length

# ---------- film window ----------
$env:CLEAN_PATH = $cleanPath
$inner = "`$env:Path=`$env:CLEAN_PATH; Remove-Item Env:CLEAN_PATH -ErrorAction SilentlyContinue; `$Host.UI.RawUI.WindowTitle='PowerShell'; Set-Location '$proj'; Clear-Host"
$hostProc = Start-Process powershell -ArgumentList "-NoLogo -NoExit -Command `"$inner`"" -PassThru -WindowStyle Maximized
Start-Sleep -Seconds 8
"HOST_PID=" + $hostProc.Id

$ws = New-Object -ComObject WScript.Shell
$ws.AppActivate($hostProc.Id) | Out-Null
Start-Sleep -Milliseconds 900

function Send-Text {
  param([string]$t, [int]$d = 30)
  foreach ($ch in $t.ToCharArray()) {
    $s = [string]$ch
    if ($s -match '[+^%~(){}]') { $s = '{' + $s + '}' }
    $ws.SendKeys($s)
    Start-Sleep -Milliseconds $d
  }
}
function Send-Line {
  param([string]$t, [int]$d = 30)
  Send-Text -t $t -d $d
  Start-Sleep -Milliseconds 300
  $ws.SendKeys('{ENTER}')
}

$ffmpeg = Get-ChildItem -Path 'C:\ProgramData\chocolatey\lib' -Filter ffmpeg.exe -Recurse -ErrorAction SilentlyContinue | Select-Object -First 1 -ExpandProperty FullName
if (-not $ffmpeg) { $ffmpeg = (Get-Command ffmpeg -ErrorAction SilentlyContinue).Source }
"FFMPEG=$ffmpeg"

function Start-Rec {
  param([string]$file)
  $mkv = [System.IO.Path]::ChangeExtension($file, '.mkv')
  if (Test-Path $mkv) { Remove-Item $mkv -Force }
  $psi = New-Object System.Diagnostics.ProcessStartInfo
  $psi.FileName = $ffmpeg
  $psi.Arguments = "-hide_banner -y -f gdigrab -framerate 30 -i desktop -pix_fmt yuv420p -c:v libx264 -preset veryfast -crf 20 `"$mkv`""
  $psi.UseShellExecute = $false
  $psi.RedirectStandardInput = $true
  $psi.RedirectStandardError = $true
  $psi.RedirectStandardOutput = $true
  $proc = [System.Diagnostics.Process]::Start($psi)
  return @{ proc = $proc; mkv = $mkv }
}
function Stop-Rec {
  param($rec, [string]$file, [string]$id)
  $p = $rec.proc
  for ($i = 0; $i -lt 3; $i++) {
    try { $p.StandardInput.WriteLine('q'); $p.StandardInput.Flush() } catch {}
    if ($p.WaitForExit(12000)) { break }
  }
  "REC_EXITED=" + $p.HasExited
  if (-not $p.HasExited) { try { $p.Kill() } catch {}; Start-Sleep -Seconds 2 }
  "MKV_BYTES=" + (Get-Item $rec.mkv).Length
  & $ffmpeg -hide_banner -loglevel error -y -i $rec.mkv -c copy -movflags +faststart $file 2>&1 | ForEach-Object { "REMUX=" + $_ }
  if (Test-Path $file) {
    "CLIP=$id BYTES=" + (Get-Item $file).Length
    foreach ($t in @(3, 15, 30, 45, 60, 75)) {
      $png = Join-Path $outDir ("{0}-t{1}.png" -f $id, $t)
      & $ffmpeg -hide_banner -loglevel error -y -ss $t -i $file -frames:v 1 -update 1 $png 2>&1 | ForEach-Object { "FRAME_ERR=" + $_ }
      if (Test-Path $png) { "FRAME=" + $t + " " + (Get-Item $png).Length }
    }
  } else { "CLIP=$id MISSING" }
}

# ================= CAP-03 =================
if ($Clips -match 'CAP-03') {
  $file = Join-Path $outDir 'CAP-03.mp4'
  $ws.AppActivate($hostProc.Id) | Out-Null
  Start-Sleep -Milliseconds 800
  $rec = Start-Rec -file $file
  Start-Sleep -Seconds 3
  Send-Line 'Get-Command python | Select-Object -ExpandProperty Source' -d 35
  Start-Sleep -Seconds 5
  $cmd2 = '$env:PATH = $env:PATH -replace [regex]::Escape((Split-Path (Get-Command python).Source)), ' + "''"
  Send-Line $cmd2 -d 30
  Start-Sleep -Seconds 3
  Send-Line 'python --version' -d 40
  Start-Sleep -Seconds 5
  $cmd3 = '$env:PATH = $env:Path + '';'' + ''' + $pyDir + ''''
  Send-Line $cmd3 -d 30
  Start-Sleep -Seconds 2
  Send-Line 'python --version' -d 40
  Start-Sleep -Seconds 6
  Stop-Rec -rec $rec -file $file -id 'CAP-03'
}


# ================= PROBE (pymanager capability, not a clip) =================
if ($Clips -match 'PROBE') {
  Add-Type -AssemblyName System.Drawing
  $b = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds
  $bmp2 = New-Object System.Drawing.Bitmap $b.Width, $b.Height
  $g2 = [System.Drawing.Graphics]::FromImage($bmp2)
  $g2.CopyFromScreen($b.Location, [System.Drawing.Point]::Empty, $b.Size)
  $g2.Dispose()
  $bmp2.Save((Join-Path $outDir 'PROBE-desktop.png'), [System.Drawing.Imaging.ImageFormat]::Png)
  $bmp2.Dispose()
  "PROBE_SCREEN=$($b.Width)x$($b.Height)"
  $msix = Join-Path $env:TEMP 'pymanager.msix'
  Invoke-WebRequest 'https://www.python.org/ftp/python/pymanager/python-manager-26.5.msix' -OutFile $msix
  "PROBE_MSIX=" + (Get-Item $msix).Length
  try { Add-AppxPackage -Path $msix -ErrorAction Stop; "PROBE_ADDAPPX=OK" } catch { "PROBE_ADDAPPX_FAIL=" + $_.Exception.Message }
  Get-AppxPackage | Where-Object { $_.Name -like '*ython*' } | ForEach-Object { "PROBE_PKG=" + $_.Name + "|" + $_.Version + "|" + $_.PackageFullName }
  $env:Path = [Environment]::GetEnvironmentVariable('Path','Machine') + ';' + [Environment]::GetEnvironmentVariable('Path','User')
  "PROBE_WHERE_PY=" + (((where.exe py) 2>&1) | Out-String).Trim()
  "PROBE_PY_VERSION=" + (((py --version) 2>&1) | Out-String).Trim()
  "PROBE_PY_LIST=" + (((py list --online 3.14) 2>&1) | Out-String).Trim()
}

Get-ChildItem $outDir | ForEach-Object { "ARTIFACT=" + $_.Name + " " + $_.Length }
Stop-Process -Id $hostProc.Id -Force -ErrorAction SilentlyContinue
Stop-Transcript | Out-Null
