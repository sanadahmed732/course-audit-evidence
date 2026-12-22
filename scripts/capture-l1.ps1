param([string]$Clips = 'CAP-03', [switch]$NoPSReadLine)

$ErrorActionPreference = 'Continue'
$ProgressPreference = 'SilentlyContinue'
$repoDir = $PWD.Path
$outDir = Join-Path $repoDir 'out'
New-Item -ItemType Directory -Force $outDir | Out-Null
if ($env:GITHUB_RUN_ID) { $runTag = $env:GITHUB_RUN_ID } else { $runTag = 'local' }
Start-Transcript -Path (Join-Path $outDir ("capture-" + $runTag + ".log")) -Force | Out-Null
$env:Path = (@($env:Path.Split(';') | Where-Object { $_ -and $_ -notmatch 'hostedtoolcache' }) -join ';')
& tzutil /s "Egypt Standard Time" 2>&1 | Out-Null
"TIME=" + (Get-Date -Format 'yyyy-MM-dd HH:mm:ss') + " TZ=" + ((tzutil /g) -join '')
$clipList = @($Clips.Split(',') | ForEach-Object { $_.Trim().ToUpper() })
"CLIPS=" + ($clipList -join '|')
"WINGET_CMD=" + [bool](Get-Command winget -ErrorAction SilentlyContinue)
if (Get-Command winget -ErrorAction SilentlyContinue) {
  "WINGET_VER=" + ((winget --version 2>&1) | Out-String).Trim()
  "WINGET_SRC=" + ((((winget source list 2>&1) | Out-String) -replace "\r?\n", ' / ').Trim())
  "WINGET_SHOW=" + ((((winget show 9NQ7512CXL7T -e --accept-source-agreements 2>&1) | Out-String) -replace "\r?\n", ' / ').Trim())
}
function Want($c) { return ($clipList -contains $c) }

# ---------------- display ----------------
$cs = [System.Text.Encoding]::UTF8.GetString([Convert]::FromBase64String($env:DISP_CS))
Add-Type -TypeDefinition $cs
"DISP_SET=" + [Disp]::SetMode(1920, 1080)
Start-Sleep -Seconds 2
Add-Type -AssemblyName System.Windows.Forms
[System.Windows.Forms.Screen]::AllScreens | ForEach-Object { "SCREEN=" + $_.Bounds.Width + "x" + $_.Bounds.Height }

# ---------------- 150% display scaling ----------------
try {
  Set-ItemProperty 'HKCU:\Control Panel\Desktop' -Name LogPixels -Value 144 -Type DWord -Force
  New-Item -Path 'HKCU:\Control Panel\Desktop\WindowMetrics' -Force | Out-Null
  Set-ItemProperty 'HKCU:\Control Panel\Desktop\WindowMetrics' -Name AppliedDPI -Value 144 -Type DWord -Force
  "DPI_REG=144"
} catch { "DPI_REG_FAIL=" + $_.Exception.Message }
try {
  Add-Type -TypeDefinition 'using System;using System.Runtime.InteropServices;public class DpiOv { [DllImport("user32.dll", SetLastError=true)] public static extern bool SystemParametersInfo(uint a, uint b, IntPtr c, uint d); }'
  $r1 = [DpiOv]::SystemParametersInfo(0x009A, 2, [IntPtr]::Zero, 0x0001 -bor 0x0002)
  $r2 = [DpiOv]::SystemParametersInfo(0x009A, 0, [IntPtr]::Zero, 0x0001 -bor 0x0002)
  "DPI_OVERRIDE=" + $r1 + "/" + $r2
} catch { "DPI_OVERRIDE_FAIL=" + $_.Exception.Message }
Add-Type -AssemblyName System.Windows.Forms
$sb = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds
$wa = [System.Windows.Forms.Screen]::PrimaryScreen.WorkingArea
"TBAR=" + ($sb.Height - $wa.Height)

# ---------------- wallpaper ----------------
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

# ---------------- console look ----------------
function Set-ConsoleLook([string]$face) {
  foreach ($k in @('HKCU:\Console', 'HKCU:\Console\powershell.exe')) {
    New-Item -Path $k -Force | Out-Null
    Set-ItemProperty $k -Name FaceName -Value $face
    Set-ItemProperty $k -Name FontFamily -Value 54 -Type DWord
    Set-ItemProperty $k -Name FontSize -Value 0x00150000 -Type DWord
    Set-ItemProperty $k -Name FontWeight -Value 400 -Type DWord
    Set-ItemProperty $k -Name ScreenBufferSize -Value ((300 -shl 16) -bor 180) -Type DWord
    Set-ItemProperty $k -Name ColorTable00 -Value 0x00000000 -Type DWord
    Set-ItemProperty $k -Name ColorTable07 -Value 0x00C0C0C0 -Type DWord
    Set-ItemProperty $k -Name ScreenColors -Value 0x00000007 -Type DWord
    Set-ItemProperty $k -Name PopupColors -Value 0x000000F5 -Type DWord
  }
}
Set-ConsoleLook 'Consolas'

# ---------------- force legacy console host + big terminal font ----------------
try {
  New-Item -Path 'HKCU:\Console\%%Startup' -Force | Out-Null
  Set-ItemProperty 'HKCU:\Console\%%Startup' -Name 'DelegationConsole' -Value '{B23D10C0-E52E-411E-9D5B-C09FDF709C7D}' -Force
  Set-ItemProperty 'HKCU:\Console\%%Startup' -Name 'DelegationTerminal' -Value '{B23D10C0-E52E-411E-9D5B-C09FDF709C7D}' -Force
  "DELEG=conhost"
} catch { "DELEG_FAIL=" + $_.Exception.Message }
$wtCfg = @'
{"$schema":"https://aka.ms/terminal-profiles-schema","profiles":{"defaults":{"font":{"face":"Consolas","size":15.5}}},"showTabsInTitlebar":false,"alwaysShowTabs":false,"showTerminalTitleInTitlebar":false,"launchMode":"focus"}
'@
$wtDirs = @(
  (Join-Path $env:LOCALAPPDATA 'Packages\Microsoft.WindowsTerminal_8wekyb3d8bbwe\LocalState'),
  (Join-Path $env:LOCALAPPDATA 'Packages\Microsoft.WindowsTerminalPreview_8wekyb3d8bbwe\LocalState'),
  (Join-Path $env:LOCALAPPDATA 'Microsoft\Windows Terminal')
)
foreach ($d in $wtDirs) { if (Test-Path $d) { try { [System.IO.File]::WriteAllText((Join-Path $d 'settings.json'), $wtCfg, (New-Object System.Text.UTF8Encoding($false))); "WT_CFG=" + $d } catch { "WT_CFG_FAIL=" + $d } } }

# ---------------- taskbar made the same on every image ----------------
$adv = 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Explorer\Advanced'
New-Item -Path $adv -Force | Out-Null
Set-ItemProperty $adv -Name TaskbarAl -Value 0 -Type DWord -Force
Set-ItemProperty $adv -Name TaskbarSi -Value 0 -Type DWord -Force
Set-ItemProperty $adv -Name ShowTaskViewButton -Value 0 -Type DWord -Force
Set-ItemProperty $adv -Name TaskbarDa -Value 0 -Type DWord -Force
New-Item -Path 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Search' -Force | Out-Null
Set-ItemProperty 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Search' -Name SearchboxTaskbarMode -Value 1 -Type DWord -Force
Stop-Process -Name explorer -Force -ErrorAction SilentlyContinue
Start-Sleep -Seconds 6
if (-not (Get-Process explorer -ErrorAction SilentlyContinue)) { Start-Process explorer.exe | Out-Null; Start-Sleep -Seconds 8 }
"EXPLORER=" + [bool](Get-Process explorer -ErrorAction SilentlyContinue)
Start-Sleep -Seconds 6

# ---------------- stage hygiene ----------------
Add-Type -TypeDefinition 'using System;using System.Runtime.InteropServices;public class Stg { [DllImport("user32.dll",CharSet=CharSet.Auto)] public static extern IntPtr FindWindow(string c,string n); [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h,int c); [DllImport("user32.dll")] public static extern bool SetWindowPos(IntPtr h,IntPtr a,int x,int y,int w,int ht,uint f); }'
$stageCs = @'
using System;
using System.Text;
using System.Collections.Generic;
using System.Runtime.InteropServices;
public class Stage {
  delegate bool EnumProc(IntPtr h, IntPtr l);
  [DllImport("user32.dll")] static extern bool EnumWindows(EnumProc cb, IntPtr l);
  [DllImport("user32.dll")] static extern bool IsWindowVisible(IntPtr h);
  [DllImport("user32.dll")] static extern int GetClassName(IntPtr h, StringBuilder s, int n);
  [DllImport("user32.dll")] static extern int GetWindowText(IntPtr h, StringBuilder s, int n);
  [DllImport("user32.dll")] static extern uint GetWindowThreadProcessId(IntPtr h, out uint pid);
  [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int c);
  [DllImport("user32.dll")] public static extern bool SetWindowPos(IntPtr h, IntPtr a, int x, int y, int w, int ht, uint f);
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
  [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
  [DllImport("kernel32.dll")] public static extern uint SetThreadExecutionState(uint f);
  [StructLayout(LayoutKind.Sequential)] public struct RECT { public int Left, Top, Right, Bottom; }
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECT r);
  public static string RectOf(IntPtr h) {
    RECT r; if (!GetWindowRect(h, out r)) return "RECT_FAIL";
    return r.Left + "," + r.Top + "," + (r.Right - r.Left) + "x" + (r.Bottom - r.Top);
  }
  public static bool IsFullScreen(IntPtr h) {
    RECT r; if (!GetWindowRect(h, out r)) return false;
    return (r.Right - r.Left) >= 1850 && (r.Bottom - r.Top) >= 1000;
  }
  public static void Awake() { SetThreadExecutionState(0x80000000 | 0x00000001 | 0x00000002); }
  public static List<string> Hidden = new List<string>();
  public static int HideAllExcept(IntPtr keep) {
    Hidden.Clear();
    if (keep == IntPtr.Zero) { Hidden.Add("KEEP_ZERO_ABORT"); return -1; }
    EnumWindows(delegate(IntPtr h, IntPtr l) {
      if (h == keep) return true;
      if (!IsWindowVisible(h)) return true;
      StringBuilder c = new StringBuilder(256); GetClassName(h, c, 256);
      string cls = c.ToString();
      if (cls == "Progman" || cls == "WorkerW") return true;
      StringBuilder t = new StringBuilder(256); GetWindowText(h, t, 256);
      ShowWindow(h, 0);
      Hidden.Add(cls + "|" + t.ToString());
      return true;
    }, IntPtr.Zero);
    return Hidden.Count;
  }
  public static List<IntPtr> VisibleByClass(string want) {
    List<IntPtr> res = new List<IntPtr>();
    EnumWindows(delegate(IntPtr h, IntPtr l) {
      if (!IsWindowVisible(h)) return true;
      StringBuilder c = new StringBuilder(256); GetClassName(h, c, 256);
      if (c.ToString() == want) res.Add(h);
      return true;
    }, IntPtr.Zero);
    return res;
  }
  public static List<IntPtr> VisibleByTitle(string want) {
    List<IntPtr> res = new List<IntPtr>();
    EnumWindows(delegate(IntPtr h, IntPtr l) {
      if (!IsWindowVisible(h)) return true;
      StringBuilder t = new StringBuilder(256); GetWindowText(h, t, 256);
      if (t.ToString() == want) res.Add(h);
      return true;
    }, IntPtr.Zero);
    return res;
  }
  public static string TitleOf(IntPtr h) {
    StringBuilder t = new StringBuilder(256); GetWindowText(h, t, 256); return t.ToString();
  }
  public static IntPtr FindByPid(int pid) {
    IntPtr found = IntPtr.Zero;
    EnumWindows(delegate(IntPtr h, IntPtr l) {
      uint p; GetWindowThreadProcessId(h, out p);
      if ((int)p != pid) return true;
      if (!IsWindowVisible(h)) return true;
      StringBuilder t = new StringBuilder(256); GetWindowText(h, t, 256);
      if (t.Length == 0) return true;
      found = h; return false;
    }, IntPtr.Zero);
    return found;
  }
}
'@
Add-Type -TypeDefinition $stageCs
function Hide-Stage([IntPtr]$keep) {
  $n = [Stage]::HideAllExcept($keep)
  Write-Host ("STAGE_HIDDEN=" + $n)
  $titles = ($script:hidTitles = @([Stage]::Hidden)) | Where-Object { $_ -notmatch '^(Progman|WorkerW)' } | Select-Object -First 8
  Write-Host ("HIDDEN_LIST=" + (($titles | ForEach-Object { ($_ -split '\|')[0] }) -join ','))
  $tb = [Stg]::FindWindow('Shell_TrayWnd', $null)
  if ($tb -ne [IntPtr]::Zero) { [void][Stg]::ShowWindow($tb, 0); Write-Host "TBAR_HIDDEN=1" }
}
function Place-Window([IntPtr]$h, [int]$x, [int]$y, [int]$w, [int]$ht) {
  [void][Stg]::ShowWindow($h, 9)
  Start-Sleep -Milliseconds 500
  [void][Stg]::SetWindowPos($h, [IntPtr]::Zero, $x, $y, $w, $ht, 0x0040)
  Write-Host ("PLACED=" + $x + "," + $y + " " + $w + "x" + $ht)
}

function Get-ScreenColors {
  Add-Type -AssemblyName System.Drawing -ErrorAction SilentlyContinue
  Add-Type -AssemblyName System.Windows.Forms -ErrorAction SilentlyContinue
  $b = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds
  $bmp = New-Object System.Drawing.Bitmap 320, 180
  $g = [System.Drawing.Graphics]::FromImage($bmp)
  $g.CopyFromScreen($b.Location, [System.Drawing.Point]::Empty, (New-Object System.Drawing.Size 320, 180))
  $g.Dispose()
  $set = New-Object 'System.Collections.Generic.HashSet[int]'
  for ($y = 0; $y -lt 180; $y += 2) { for ($x = 0; $x -lt 320; $x += 2) { [void]$set.Add($bmp.GetPixel($x, $y).ToArgb()) } }
  $bmp.Dispose()
  return $set.Count
}
function Focus-Film {
  $h = $script:filmHwnd
  if (-not $h -or $h -eq [IntPtr]::Zero) { return }
  [void][Stage]::ShowWindow($h, 3)
  [void][Stage]::SetForegroundWindow($h)
  Write-Host "FILM_MAXIMIZED=1"
  Start-Sleep -Milliseconds 250
  $fg = [Stage]::GetForegroundWindow()
  if ($fg -ne $h) { [void][Stage]::ShowWindow($h, 3); [void][Stage]::SetForegroundWindow($h); Start-Sleep -Milliseconds 250; $fg = [Stage]::GetForegroundWindow() }
  Write-Host ("FOCUS_FILM=" + ($fg -eq $h))
}
function Ensure-Film([int]$timeoutSec = 90) {
  $h = $script:filmHwnd
  if (-not $h -or $h -eq [IntPtr]::Zero) { Write-Host "FILM_READY=False REASON=NO_HWND"; return $false }
  $deadline = (Get-Date).AddSeconds($timeoutSec)
  while ((Get-Date) -lt $deadline) {
    [Stage]::Awake()
    [void][Stage]::ShowWindow($h, 3)
    [void][Stage]::SetForegroundWindow($h)
    Start-Sleep -Milliseconds 700
    $fg = [Stage]::GetForegroundWindow()
    $full = [Stage]::IsFullScreen($h)
    if ($fg -eq $h -and $full) { Write-Host ("FILM_READY=True WAIT=" + [int]((Get-Date) - ($deadline.AddSeconds(-$timeoutSec))).TotalSeconds + " RECT=" + [Stage]::RectOf($h)); return $true }
  }
  Write-Host ("FILM_READY=False FG=" + [Stage]::GetForegroundWindow() + " FULL=" + [Stage]::IsFullScreen($h) + " RECT=" + [Stage]::RectOf($h))
  return $false
}
function Wait-ScreenReady([int]$timeoutSec = 45, [int]$minColors = 100) {
  $deadline = (Get-Date).AddSeconds($timeoutSec)
  $c = 0
  while ((Get-Date) -lt $deadline) {
    $c = Get-ScreenColors
    if ($c -ge $minColors) { Write-Host ("SCREEN_READY=" + $c); return $true }
    Start-Sleep -Seconds 1
  }
  Write-Host ("SCREEN_NOT_READY=" + $c)
  return $false
}
function Start-FilmWindow([string]$pathValue) {
  $script:curPath = $pathValue
  $env:CLEAN_PATH = $pathValue
  $extra = ''
  if ($NoPSReadLine) { $extra = 'Remove-Module PSReadLine -ErrorAction SilentlyContinue; ' }
  $fontPs = Join-Path $repoDir 'scripts/bigfont.ps1'
  $inner = "& '$fontPs'; `$env:Path=`$env:CLEAN_PATH; `$env:PSModulePath=`$env:USERPROFILE+'\Documents\WindowsPowerShell\Modules;'+`$env:ProgramFiles+'\WindowsPowerShell\Modules;'+`$env:SystemRoot+'\system32\WindowsPowerShell\v1.0\Modules'; Remove-Item Env:CLEAN_PATH -ErrorAction SilentlyContinue; $extra`$Host.UI.RawUI.WindowTitle='FILMONLY7'; Set-Location '$proj'; Clear-Host"
  $before = @([Stage]::VisibleByTitle('FILMONLY7')) + @([Stage]::VisibleByClass('ConsoleWindowClass'))
  Write-Host ("CONSOLES_BEFORE=" + ($before -join ','))
  $p = Start-Process conhost -ArgumentList "powershell.exe -NoLogo -NoExit -Command `"$inner`"" -PassThru -WindowStyle Maximized
  "LAUNCH=conhost"
  Start-Sleep -Seconds 7
  $bfLog = Join-Path $env:TEMP 'bigfont.log'
  if (Test-Path $bfLog) { Write-Host ("FONTLOG=" + ((Get-Content $bfLog -Raw) -replace "`r?`n", " | ")) } else { Write-Host "FONTLOG=missing" }
  $ws.AppActivate($p.Id) | Out-Null
  Start-Sleep -Milliseconds 900
  $h0 = [IntPtr]::Zero
  $try = 0
  while (($h0 -eq [IntPtr]::Zero) -and ($try -lt 30)) {
    $now = @([Stage]::VisibleByTitle('FILMONLY7')) + @([Stage]::VisibleByClass('ConsoleWindowClass'))
    $new = $now | Where-Object { $before -notcontains $_ } | Select-Object -First 1
    if ($new) { $h0 = [IntPtr]$new } else { Start-Sleep -Milliseconds 500; $try++ }
  }
  if ($h0 -eq [IntPtr]::Zero) { $p.Refresh(); if ($p.MainWindowHandle -ne [IntPtr]::Zero) { $h0 = $p.MainWindowHandle } }
  $script:filmHwnd = $h0
  Write-Host ("FILM_HWND=" + $h0 + " TITLE=" + $(if ($h0 -ne [IntPtr]::Zero) { [Stage]::TitleOf($h0) } else { '' }) + " TRY=" + $try)
  if ($h0 -ne [IntPtr]::Zero) { Write-Host ("FILM_OK=" + $script:recTarget) }
  if ($h0 -ne [IntPtr]::Zero) { Place-Window $h0 0 0 1920 1080 }
  try {
    if (-not ([System.Management.Automation.PSTypeName]'W32M').Type) {
      Add-Type -TypeDefinition 'using System; using System.Runtime.InteropServices; public class W32M { [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h,int c); [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h); }'
    }
    $p.Refresh()
    $h = $p.MainWindowHandle
    if ($h -ne [IntPtr]::Zero) { [W32M]::ShowWindow($h, 3) | Out-Null; [W32M]::SetForegroundWindow($h) | Out-Null; Write-Host "WINDOW_MAX=1" }
  } catch { Write-Host ("WINDOW_MAX_FAIL=" + $_.Exception.Message) }
  Start-Sleep -Milliseconds 800
  return $p
}
function Close-FilmWindow($p) {
  try { $ws.AppActivate($p.Id) | Out-Null; Start-Sleep -Milliseconds 500; $ws.SendKeys('exit{ENTER}') } catch {}
  if (-not $p.WaitForExit(15000)) { try { $p.Kill() } catch {} }
  Start-Sleep -Seconds 3
}
function Send-Text([string]$t, [int]$d = 30) {
  foreach ($ch in $t.ToCharArray()) {
    $s = [string]$ch
    if ($s -match '[+^%~(){}]') { $s = '{' + $s + '}' }
    $ws.SendKeys($s)
    Start-Sleep -Milliseconds $d
  }
}
function Send-Line([string]$t, [int]$d = 30) {
  [void][Stage]::SetForegroundWindow($script:filmHwnd)
  $f = Join-Path $env:TEMP 'inject.txt'
  [System.IO.File]::WriteAllText($f, $t, (New-Object System.Text.UTF8Encoding($false)))
  $r = & powershell -NoProfile -ExecutionPolicy Bypass -File $injectPs1 -TargetPid $script:win.Id -TextFile $f -DelayMs $d 2>&1
  Write-Host ("SEND_LINE=" + ($r -join ' '))
  Start-Sleep -Milliseconds 600
  $ws.SendKeys('{ENTER}')
  Start-Sleep -Milliseconds 500
}
$injectPs1 = Join-Path $repoDir 'scripts/inject.ps1'
function Send-LineU([string]$t, [int]$d = 25) {
  [void][Stage]::SetForegroundWindow($script:filmHwnd)
  $f = Join-Path $env:TEMP 'inject.txt'
  [System.IO.File]::WriteAllText($f, $t, (New-Object System.Text.UTF8Encoding($false)))
  $r = & powershell -NoProfile -ExecutionPolicy Bypass -File $injectPs1 -TargetPid $script:win.Id -TextFile $f -DelayMs $d 2>&1
  "SEND_LINEU=" + ($r -join ' ')
  Start-Sleep -Milliseconds 600
  $ws.SendKeys('{ENTER}')
  Start-Sleep -Milliseconds 400
}
function Wait-Until([scriptblock]$cond, [int]$timeoutSec = 180, [int]$intervalMs = 2000) {
  $deadline = (Get-Date).AddSeconds($timeoutSec)
  while ((Get-Date) -lt $deadline) { if (& $cond) { return $true }; Start-Sleep -Milliseconds $intervalMs }
  return $false
}

# ---------------- recorder ----------------
$ffmpeg = Get-ChildItem -Path 'C:\ProgramData\chocolatey\lib' -Filter ffmpeg.exe -Recurse -ErrorAction SilentlyContinue | Select-Object -First 1 -ExpandProperty FullName
if (-not $ffmpeg) { $ffmpeg = (Get-Command ffmpeg -ErrorAction SilentlyContinue).Source }
"FFMPEG=$ffmpeg"
$script:recTarget = 'desktop'
$script:keepHwnd = [IntPtr]::Zero
function Start-Guard([IntPtr]$keep) {
  if ($keep -eq [IntPtr]::Zero) { return }
  if ($script:guard) { try { Stop-Job $script:guard -ErrorAction SilentlyContinue; Remove-Job $script:guard -Force -ErrorAction SilentlyContinue } catch {} }
  $cs = $stageCs
  $script:guard = Start-Job -ScriptBlock {
    param($cs, $keep)
    Add-Type -TypeDefinition $cs
    $h = [IntPtr]$keep
    while ($true) {
      [Stage]::Awake()
      [void][Stage]::HideAllExcept($h)
      [void][Stage]::ShowWindow($h, 3)
      [void][Stage]::SetForegroundWindow($h)
      Start-Sleep -Milliseconds 1200
    }
  } -ArgumentList $cs, [int64]$keep
  Write-Host ("GUARD_STARTED=" + $script:guard.Id + " KEEP=" + $keep)
}
function Stop-Guard {
  if ($script:guard) {
    try { Stop-Job $script:guard -ErrorAction SilentlyContinue } catch {}
    try { Remove-Job $script:guard -Force -ErrorAction SilentlyContinue } catch {}
    Write-Host "GUARD_STOPPED"
    $script:guard = $null
  }
}
function Start-Rec([string]$file) {
  if (Test-Path $file) { Remove-Item $file -Force -ErrorAction SilentlyContinue }
  $mkv = [System.IO.Path]::ChangeExtension($file, ('-' + (Get-Random -Minimum 100000 -Maximum 999999) + '.mkv'))
  if (Test-Path $mkv) { Remove-Item $mkv -Force }
  $psi = New-Object System.Diagnostics.ProcessStartInfo
  $psi.FileName = $ffmpeg
  $src = 'desktop'
  if ($script:recTarget) { $src = $script:recTarget }
  Write-Host ("REC_SRC=" + $src)
  $psi.Arguments = "-hide_banner -y -f gdigrab -framerate 30 -i `"$src`" -vf `"scale=trunc(iw/2)*2:trunc(ih/2)*2`" -pix_fmt yuv420p -c:v libx264 -preset veryfast -crf 20 `"$mkv`""
  $psi.UseShellExecute = $false
  $psi.RedirectStandardInput = $true
  $psi.RedirectStandardError = $false
  $psi.RedirectStandardOutput = $false
  $proc = [System.Diagnostics.Process]::Start($psi)
  Start-Sleep -Seconds 2
  $keep = $script:keepHwnd
  if ($keep -eq [IntPtr]::Zero) { $keep = $script:filmHwnd }
  Start-Guard $keep
  [Stage]::Awake()
  if ($keep -ne [IntPtr]::Zero) { [void][Stage]::ShowWindow($keep, 3) }
  Start-Sleep -Seconds 2
  $sz = 0
  if (Test-Path $mkv) { $sz = (Get-Item $mkv).Length }
  Write-Host ("REC_EARLY=" + $sz)
  return @{ proc = $proc; mkv = $mkv }
}
function Stop-Rec($rec, [string]$file, [string]$id) {
  Stop-Guard
  $p = $rec.proc
  for ($i = 0; $i -lt 3; $i++) {
    try { $p.StandardInput.WriteLine('q'); $p.StandardInput.Flush() } catch {}
    if ($p.WaitForExit(12000)) { break }
  }
  if (-not $p.HasExited) { try { $p.Kill() } catch {}; Start-Sleep -Seconds 2 }
  $mkvLen = 0
  if (Test-Path $rec.mkv) { $mkvLen = (Get-Item $rec.mkv).Length }
  "REC_EXITED=" + $p.HasExited + " MKV=" + $mkvLen
  if ($mkvLen -lt 10000) { "REC_FAILED=" + $id; if (Test-Path $file) { Remove-Item $file -Force -ErrorAction SilentlyContinue }; return }
  & $ffmpeg -hide_banner -loglevel error -y -i $rec.mkv -c copy -movflags +faststart $file 2>&1 | ForEach-Object { "REMUX=" + $_ }
  if (Test-Path $file) {
    "CLIP=$id BYTES=" + (Get-Item $file).Length
    foreach ($t in @(3, 15, 30, 45, 60, 75, 90, 110)) {
      $png = Join-Path $outDir ("{0}-t{1}.png" -f $id, $t)
      & $ffmpeg -hide_banner -loglevel error -y -ss $t -i $file -frames:v 1 -update 1 $png 2>&1 | ForEach-Object { "FRAME_ERR=" + $_ }
      if (Test-Path $png) { "FRAME=" + $t + " " + (Get-Item $png).Length }
    }
  } else { "CLIP=$id MISSING" }
}
# ======================= Lecture 2 · Git Bash harness =======================
$script:usePS = ($Clips -match '^(PS-|L1-)')
$script:minClipBytes = 300000
$outDir = Join-Path $PWD 'out'
New-Item -ItemType Directory -Force $outDir | Out-Null
$ffmpeg = 'ffmpeg'
$ws = New-Object -ComObject WScript.Shell
$git = 'C:\Program Files\Git'
$mintty = Join-Path $git 'usr\bin\mintty.exe'
$bash = Join-Path $git 'bin\bash.exe'
$root = 'C:\course\01'
$rootB = '/c/course/01'
"GIT_PRESENT=" + (Test-Path $mintty) + " BASH=" + (Test-Path $bash)

# ---- work folder + starter files (once, before any clip) ----
New-Item -ItemType Directory -Force (Join-Path $root 'logs') | Out-Null
New-Item -ItemType Directory -Force (Join-Path $root 'build') | Out-Null
$logLines = @()
for ($i=1; $i -le 40; $i++) {
  if ($i -eq 7)  { $logLines += "2026-12-21 03:12:44 ERROR job-1042 extract failed: source timeout" }
  elseif ($i -eq 8) { $logLines += "2026-12-21 03:12:45 WARN  retry 1 of 3" }
  elseif ($i -eq 19) { $logLines += "2026-12-21 03:41:02 ERROR job-1042 extract failed: source timeout" }
  elseif ($i -eq 20) { $logLines += "2026-12-21 03:41:03 error handled: switching to backup source" }
  elseif ($i -eq 33) { $logLines += "2026-12-21 04:02:10 INFO  job-1042 finished ok rows=18422" }
  else { $logLines += ("2026-12-21 03:{0:00}:00 INFO  batch {1} processed" -f (($i*7) % 60), $i) }
}
[System.IO.File]::WriteAllLines((Join-Path $root 'logs\app.log'), $logLines, (New-Object System.Text.UTF8Encoding($false)))
[System.IO.File]::WriteAllLines((Join-Path $root 'logs\old.log'), @("2026-12-20 23:00:00 INFO old run", "2026-12-20 23:01:00 INFO done"), (New-Object System.Text.UTF8Encoding($false)))
[System.IO.File]::WriteAllText((Join-Path $root 'notes.txt'), "first note`nsecond note`n", (New-Object System.Text.UTF8Encoding($false)))
[System.IO.File]::WriteAllText((Join-Path $root '.env'), "SOURCE=backup`n", (New-Object System.Text.UTF8Encoding($false)))
$rc = @"
PS1='\[\e]0;FILMONLY7\a\]\u@\h:\w\$ '
cd /c/course/01
clear
"@
[System.IO.File]::WriteAllText('C:\course\01\.rc', $rc, (New-Object System.Text.UTF8Encoding($false)))
"SETUP=ok"

function End-Clip($rec, [string]$id) {
  if (-not $rec) { Write-Host ("END_SKIP=" + $id); return }
  Wait-ScreenReady -timeoutSec 20 -minColors 100 | Out-Null
  Stop-Rec -rec $rec -file (Join-Path $outDir ($id + '.mp4')) -id $id
}

# ---- typing into mintty (global unicode SendInput) ----
$typeCs = @'
using System;
using System.Runtime.InteropServices;
public class Typ {
  [StructLayout(LayoutKind.Sequential)] public struct KEYBDINPUT { public ushort wVk; public ushort wScan; public uint dwFlags; public uint time; public IntPtr dwExtraInfo; }
  [StructLayout(LayoutKind.Explicit)] public struct INPUT { [FieldOffset(0)] public uint type; [FieldOffset(8)] public KEYBDINPUT ki; }
  [DllImport("user32.dll", SetLastError=true)] public static extern uint SendInput(uint n, INPUT[] p, int cb);
  [DllImport("user32.dll")] public static extern IntPtr SetForegroundWindow(IntPtr h);
  public static void Ch(char c) {
    INPUT[] a = new INPUT[2];
    a[0].type = 1; a[0].ki.wScan = (ushort)c; a[0].ki.dwFlags = 0x0004;
    a[1].type = 1; a[1].ki.wScan = (ushort)c; a[1].ki.dwFlags = 0x0004 | 0x0002;
    SendInput(2, a, Marshal.SizeOf(typeof(INPUT)));
  }
  public static void Enter() {
    INPUT[] a = new INPUT[2];
    a[0].type = 1; a[0].ki.wVk = 0x0D;
    a[1].type = 1; a[1].ki.wVk = 0x0D; a[1].ki.dwFlags = 0x0002;
    SendInput(2, a, Marshal.SizeOf(typeof(INPUT)));
  }
}
'@
Add-Type -TypeDefinition $typeCs
Add-Type -TypeDefinition @'
using System;
using System.Runtime.InteropServices;
using System.Threading;
public class Typ2 {
  [StructLayout(LayoutKind.Sequential)] public struct KEYBDINPUT { public ushort wVk; public ushort wScan; public uint dwFlags; public uint time; public IntPtr dwExtraInfo; }
  [StructLayout(LayoutKind.Explicit)] public struct INPUT { [FieldOffset(0)] public uint type; [FieldOffset(8)] public KEYBDINPUT ki; }
  [DllImport("user32.dll")] public static extern uint SendInput(uint n, INPUT[] a, int sz);
  public static void Uni(string s, int delayMs) {
    foreach (char c in s) {
      INPUT[] a = new INPUT[2];
      a[0].type = 1; a[0].ki.wVk = 0; a[0].ki.wScan = (ushort)c; a[0].ki.dwFlags = 0x0004;
      a[1].type = 1; a[1].ki.wVk = 0; a[1].ki.wScan = (ushort)c; a[1].ki.dwFlags = 0x0006;
      SendInput(2, a, Marshal.SizeOf(typeof(INPUT)));
      Thread.Sleep(delayMs);
    }
  }
}

public class Typ3 {
  [StructLayout(LayoutKind.Sequential)] public struct KEY_EVENT_RECORD {
    public int bKeyDown; public ushort wRepeatCount; public ushort wVirtualKeyCode; public ushort wVirtualScanCode; public char UnicodeChar; public uint dwControlKeyState;
  }
  [StructLayout(LayoutKind.Explicit)] public struct INPUT_RECORD {
    [FieldOffset(0)] public ushort EventType;
    [FieldOffset(4)] public KEY_EVENT_RECORD KeyEvent;
  }
  [DllImport("kernel32.dll", SetLastError=true)] public static extern bool AttachConsole(uint pid);
  [DllImport("kernel32.dll", SetLastError=true)] public static extern bool FreeConsole();
  [DllImport("kernel32.dll", SetLastError=true)] public static extern IntPtr GetStdHandle(int n);
  [DllImport("kernel32.dll", SetLastError=true, EntryPoint="WriteConsoleInputW")] public static extern bool WriteConsoleInputW(IntPtr h, INPUT_RECORD[] b, uint n, out uint w);
  static void Put(IntPtr h, ushort vk, char c, int delayMs) {
    uint w;
    INPUT_RECORD[] a = new INPUT_RECORD[2];
    a[0].EventType = 1; a[0].KeyEvent.bKeyDown = 1; a[0].KeyEvent.wRepeatCount = 1; a[0].KeyEvent.wVirtualKeyCode = vk; a[0].KeyEvent.wVirtualScanCode = 0; a[0].KeyEvent.UnicodeChar = c; a[0].KeyEvent.dwControlKeyState = 0;
    a[1].EventType = 1; a[1].KeyEvent.bKeyDown = 0; a[1].KeyEvent.wRepeatCount = 1; a[1].KeyEvent.wVirtualKeyCode = vk; a[1].KeyEvent.wVirtualScanCode = 0; a[1].KeyEvent.UnicodeChar = c; a[1].KeyEvent.dwControlKeyState = 0;
    WriteConsoleInputW(h, a, 2, out w);
    Thread.Sleep(delayMs);
  }
  public static bool TypeLine(uint pid, string s, int delayMs) {
    FreeConsole();
    if (!AttachConsole(pid)) { return false; }
    IntPtr h = GetStdHandle(-10);
    if (h == IntPtr.Zero || h == new IntPtr(-1)) { FreeConsole(); return false; }
    foreach (char c in s) { Put(h, 0, c, delayMs); }
    Put(h, 13, '\r', delayMs);
    FreeConsole();
    return true;
  }
}

'@
function Type-Line([string]$t, [int]$d = 30) {
  if ((-not $script:filmHwnd) -or ($script:filmHwnd -eq [IntPtr]::Zero)) {
    throw ("HWND_ZERO_BEFORE_TYPING: " + $t)
  }
  $typed = $false
  $safe = ($t -match '^[A-Za-z0-9 .:_\\/-]+$')
  if ($safe -and $script:filmPid -gt 0) {
    try {
      [void]$ws.AppActivate($script:filmPid)
      Start-Sleep -Milliseconds 500
      [void][Typ]::SetForegroundWindow($script:filmHwnd)
      Start-Sleep -Milliseconds 300
      $ws.SendKeys($t)
      Start-Sleep -Milliseconds 250
      $ws.SendKeys('{ENTER}')
      $typed = $true
      Write-Host "TYPEPATH=sendkeys"
    } catch { $typed = $false; Write-Host ("SENDKEYS_FAIL=" + $_.Exception.Message) }
  }
  if (-not $typed) {
    $ws.AppActivate($script:win.Id) | Out-Null
    Start-Sleep -Milliseconds 400
    [void][Typ]::SetForegroundWindow($script:filmHwnd)
    Start-Sleep -Milliseconds 200
    [Typ2]::Uni($t, $d)
    Start-Sleep -Milliseconds 250
    [Typ]::Enter()
  }
  $script:cmdIx = [int]$script:cmdIx + 1
  if ($script:timingFile) {
    $el = [math]::Round(((Get-Date) - $script:recStart).TotalSeconds, 3)
    ('{{"ix":{0},"at":{1},"cmd":{2}}}' -f $script:cmdIx, $el, ($t | ConvertTo-Json -Compress)) |
      Add-Content -Path $script:timingFile -Encoding UTF8
  }
  Start-Sleep -Milliseconds 700
  Write-Host ("TYPED=" + $t + " HWND=" + $script:filmHwnd + " T=" + [math]::Round(((Get-Date) - $script:recStart).TotalSeconds,2))
}


function Find-ConsoleHwnd($proc, [int]$seconds) {
  $h = [IntPtr]::Zero; $try = 0
  $pids = @($proc.Id)
  try { $pids += @(Get-CimInstance Win32_Process -Filter ("ParentProcessId=" + $proc.Id) -ErrorAction Stop | Select-Object -ExpandProperty ProcessId) } catch {}
  $exited = "unknown"; try { $exited = $proc.HasExited } catch {}
  Write-Host ("LOOKUP_PIDS=" + ($pids -join ',') + " EXITED=" + $exited)
  while (($h -eq [IntPtr]::Zero) -and ($try -lt ($seconds * 2))) {
    foreach ($q in $pids) {
      try { $x = [Stage]::FindByPid([int]$q); if ($x -ne [IntPtr]::Zero) { $h = $x; break } } catch {}
    }
    if ($h -eq [IntPtr]::Zero) { try { $proc.Refresh(); $h = $proc.MainWindowHandle } catch {} }
    if ($h -eq [IntPtr]::Zero) { $h = [Stg]::FindWindow('mintty', $null) }
    if ($h -eq [IntPtr]::Zero) { $h = [Stg]::FindWindow($null, 'FILMONLY7') }
    if ($h -eq [IntPtr]::Zero) { $t = @([Stage]::VisibleByTitle('FILMONLY7')) | Select-Object -First 1; if ($t) { $h = [IntPtr]$t } }
    if ($h -eq [IntPtr]::Zero) { Start-Sleep -Milliseconds 500; $try++ }
  }
  return $h
}

function Start-BashWindow {
  $inner = "& '$repoDir\scripts\bigfont.ps1'; `$Host.UI.RawUI.WindowTitle='FILMONLY7'; `$Host.UI.RawUI.BackgroundColor='Black'; `$Host.UI.RawUI.ForegroundColor='Gray'; Set-Location '$proj'; Clear-Host"
  $h = [IntPtr]::Zero
  $p = $null
  $order = @('mintty', 'console'); if ($script:usePS) { $order = @('console', 'mintty') }
  foreach ($attempt in $order) {
    if ($attempt -eq 'mintty') {
      if ($script:usePS) {
        $psi = " -t FILMONLY7 -o FontHeight=30 -o Font=Consolas -o Columns=150 -o Rows=44 -e `"$env:SystemRoot\System32\WindowsPowerShell\v1.0\powershell.exe`" -NoLogo -NoExit"
      } else {
        $psi = " -t FILMONLY7 -o FontHeight=30 -o Font=Consolas -o Columns=150 -o Rows=44 -e `"$bash`" --rcfile /c/course/01/.rc -i"
      }
      $p = Start-Process $mintty -ArgumentList $psi -PassThru
      Write-Host ("LAUNCH=mintty pid=" + $p.Id)
      Start-Sleep -Seconds 4
      $h = Find-ConsoleHwnd $p 30
    } else {
      if (-not $script:usePS) { continue }
      $p = Start-Process "$env:SystemRoot\System32\WindowsPowerShell\v1.0\powershell.exe" -ArgumentList @('-NoLogo','-NoExit','-Command',$inner) -PassThru
      $script:filmPid = $p.Id
      Write-Host ("LAUNCH=console pid=" + $p.Id)
      Start-Sleep -Seconds 5
      $h = Find-ConsoleHwnd $p 30
    }
    Write-Host ("BASH_HWND=" + $h + " TRY=" + $attempt)
    if ($h -ne [IntPtr]::Zero) { break }
    if ($p) { try { if (-not $p.HasExited) { Stop-Process -Id $p.Id -Force -ErrorAction SilentlyContinue } } catch {} }
    Start-Sleep -Seconds 2
  }
  $script:filmHwnd = $h
  if ($h -eq [IntPtr]::Zero) {
    Write-Host "BASH_HWND_FAIL=1"
    throw "NO_WINDOW_HANDLE: the console window was not found, so no take can be typed or recorded"
  }
  Place-Window $h 0 0 1920 1080; $script:recTarget = 'hwnd=' + $h
  Start-Sleep -Seconds 2
  return $p
}

function Start-Clip([string]$id) {
  if ($script:win) { try { Stop-Process -Id $script:win.Id -Force } catch {}; Start-Sleep -Seconds 2 }
  $script:win = Start-BashWindow
  Hide-Stage -keep $script:filmHwnd
  Start-Sleep -Milliseconds 800
  [void][Typ]::SetForegroundWindow($script:filmHwnd)
  Start-Sleep -Milliseconds 600
  $rec = Start-Rec -file (Join-Path $outDir ($id + '.mp4'))
  $script:recStart = Get-Date
  $script:cmdIx = 0
  $script:timingFile = Join-Path $outDir ($id + '-timing.jsonl')
  if (Test-Path $script:timingFile) { Remove-Item $script:timingFile -Force -ErrorAction SilentlyContinue }
  Start-Sleep -Seconds 2
  [void][Typ]::SetForegroundWindow($script:filmHwnd)
  Start-Sleep -Milliseconds 800
  return $rec
}

$defs = @{
 'B-01' = @(@('cd ~',40,500), @('pwd',40,500), @('cd /c/course/01',40,500), @('pwd',40,500), @('ls',40,500), @('ls -l',40,500), @('ls -l logs',40,500), @('ls -l build',40,500), @('ls -l notes.txt',40,500), @('ls -la logs',40,500), @('cd logs',40,500), @('pwd',40,500), @('cd ..',40,500), @('ls',40,500))
 'B-02' = @(@('ls',40,500), @('ls -a',40,500), @('ls -a logs',40,500), @('ls -la',40,500))
 'B-03' = @(@('pwd',40,500), @('cd /c/course',40,500), @('pwd',40,500), @('cd 01',40,500), @('pwd',40,500), @('cd "C:\course\01"',40,500), @('pwd',40,500))
 'B-04' = @(@('cd logs',40), @('pwd',40), @('cd ..',40), @('pwd',40), @('cd ~',40), @('pwd',40), @('cd /',40), @('pwd',40), @('cd /c/course/01',40), @('cd nope',40))
 'B-05' = @(@('mkdir build',40,500), @('ls',40,500), @('mkdir -p build/tmp/cache',40,500), @('ls -R build',40,500), @('mkdir build',40,500), @('ls -la build',40,500))
 'B-06' = @(@('cp notes.txt notes-copy.txt',40), @('ls',40), @('mv notes-copy.txt build/',40), @('ls build',40), @('mv notes.txt ideas.txt',40), @('ls',40))
 'B-07' = @(@('echo "second" > build/notes-copy.txt',40,500), @('mv ideas.txt build/notes-copy.txt',40,500), @('cat build/notes-copy.txt',40,500), @('ls build',40,500))
 'B-08' = @(@('cat notes.txt',40), @('head logs/app.log',40), @('tail logs/app.log',40), @('tail -n 3 logs/app.log',40))
 'B-09' = @(@('grep ERROR logs/app.log',40), @('grep -n ERROR logs/app.log',40), @('grep -i error logs/app.log',40), @('grep -c ERROR logs/app.log',40), @('grep -v ERROR logs/app.log',40))
 'B-10' = @(@('pwd',40), @('find . -name "*.log"',40), @('find . -name "app.log"',40))
 'B-11' = @(@('cd logs',40), @('cat app.log',40), @('cd /c/course/01',40), @('cd logs/app.log',40))
 'PS-FONT' = @(@('cd C:\Users\Ahmed\data-engineering-course',30,600), @('dir',30,600), @('New-Item -ItemType Directory -Path demo-a,demo-b',30,600), @('Get-ChildItem -Directory | Select-Object Name',30,600), @('Remove-Item demo-a,demo-b -Recurse -Force',30,600))
 'PS-A' = @(
   @('cd C:\course\01',30,700),
   @('New-Item -ItemType Directory -Path 00-notes,01-foundations,02-python,03-sql,04-projects,99-scratch',22,1000),
   @('New-Item -ItemType File -Path README.md',30,800),
   @('Set-Content README.md -Value "course notes"',28,800),
   @('Get-Content README.md',30,900),
   @('Get-ChildItem -Directory | Select-Object Name',24,900),
   @('dir',25,1000),
   @('tree /F',25,1400),
   @('python --version',30,800),
   @('git --version',30,800),
   @('code --version',30,1200)
 )
 'PS-B' = @(
   @('cd C:\course\01',30,700),
   @('dir hello*',30,1000),
   @('python hello.py',30,1200),
   @('cd ..',30,800),
   @('python .\01\hello.py',28,1400),
   @('cd 01',30,800),
   @('python hello-cp.py',28,1600),
   @('[Console]::OutputEncoding = [Text.Encoding]::UTF8',24,1000),
   @('python hello-cp.py',28,1600),
   @('dir hello*',30,1000)
 )
 'PS-C' = @(
   @('cd C:\course\01',30,700),
   @('Rename-Item hello.py.txt hello.py',24,900),
   @('dir hello*',25,1000),
   @('python hello.py',30,1400),
   @('Get-ChildItem -Force | Select-Object Name',24,1000)
 )
}


# ================= LECTURE 01 (L1-*) : timing-harness takes =================
$defs['L1-A'] = @(@('cd $HOME\data-engineering-course',18,900), @('dir',18,1200), @('python hello.py',20,1600), @('Get-Location',18,1200))
$defs['L1-B'] = @(@('cd $HOME\data-engineering-course',18,900), @('New-Item -ItemType Directory -Path yesterday,today',14,1400), @('dir',18,1200), @('Set-Content yesterday\orders.txt ''امبارح: 3 طلبات''',12,1200), @('Set-Content today\orders.txt ''النهاردة: 5 طلبات''',12,1200), @('Get-Content yesterday\orders.txt',16,1400), @('Get-Content today\orders.txt',16,1400))
$defs['L1-C'] = @(@('cd $HOME\data-engineering-course',18,900), @('Get-Location',16,1100), @('cd yesterday',18,1100), @('Get-Location',16,1100), @('cd C:\Users\Public',16,1200), @('Get-Location',16,1100), @('cd ..',18,1100), @('Get-Location',16,1100), @('cd .',18,1000), @('cd ..',18,1100), @('Get-Location',16,1300))
$defs['L1-D'] = @(@('cd $HOME\data-engineering-course',18,900), @('dir',18,1200), @('python hello.py',20,1800))
$defs['L1-E'] = @(@('cd 01-foundations',18,1000), @('Get-Location',16,1300))
$defs['L1-F'] = @(@('python hello.py',20,2200))
$defs['L1-G'] = @(@('cd $HOME\data-engineering-course',18,900), @('dir hello*',18,1300), @('python hello.py',20,1700), @('Rename-Item hello.py.txt hello.py',16,1300), @('dir hello*',18,1200), @('python hello.py',20,2000))
$defs['L1-H'] = @(@('cd $HOME\data-engineering-course',18,900), @('Set-Content -Encoding utf8 hello-utf8.py ''print("مرحبا")''',14,1400), @('Set-Content -Encoding Windows-1256 hello-cp.py ''print("مرحبا")''',14,1400), @('python hello-utf8.py',20,1600), @('python hello-cp.py',20,1800), @('[Console]::OutputEncoding',18,1300), @('$OutputEncoding',18,1300), @('Format-Hex hello-cp.py | Select-Object -First 3',16,2000))
$defs['L1-I'] = @(@('cd $HOME\data-engineering-course',18,900), @('Format-Hex hello.py | Select-Object -First 3',16,2200))
$defs['L1-J'] = @(@('cd $HOME',18,900), @('New-Item -ItemType Directory -Path data-engineering-course',16,1300), @('cd data-engineering-course',18,1000), @('New-Item -ItemType Directory -Path 00-notes,01-foundations,02-python,03-sql,04-projects,99-scratch',12,1600), @('dir',18,1400), @('New-Item README.md',18,1200), @('Set-Content README.md ''مشروع كورس هندسة البيانات''',12,1400))
$defs['L1-K'] = @(@('py list',20,1800), @('py list --online 3.14',18,2600))
$defs['L1-L'] = @(@('py install 3.14.11',16,4000), @('python --version',20,1600))
$defs['L1-M'] = @(@('python --version',20,1800), @('py list',20,1800), @('Get-Command python | Select-Object -ExpandProperty Source',16,1800), @('$env:PATH = "$env:LOCALAPPDATA\Python\pythoncore-3.14.11-64;$env:PATH"',12,1400), @('python --version',20,1800))
$defs['L1-N'] = @(@('python --version; git --version; code --version',16,2200), @('& { python --version; git --version; code --version } 2>&1 | Out-File tools-versions.txt',12,2000), @('Get-Content tools-versions.txt',18,2000))
$defs['L1-O'] = @(@('cd $HOME',18,900), @('New-Item -ItemType Directory -Path data-engineering-course',16,1300), @('cd data-engineering-course',18,1000), @('New-Item -ItemType Directory -Path 00-notes,01-foundations,02-python,03-sql,04-projects,99-scratch',12,1600))
$defs['L1-P'] = @(@('Get-Location',16,1400))
$defs['L1-Q'] = @(@('cd $HOME\data-engineering-course',18,900), @('Set-Content hello.py ''print("hello from a python file")''',14,1400), @('python hello.py',20,2000))
$defs['L1-R'] = @(@('cd $HOME\data-engineering-course',18,900), @('cd ..',18,1000), @('python hello.py',20,1800), @('cd 01-foundations',18,1000), @('python hello.py',20,2000))

function Seed-L1([string]$cid) {
  $proj = Join-Path $HOME 'data-engineering-course'
  $u = New-Object System.Text.UTF8Encoding($false)
  switch ($cid) {
    'L1-A' { New-Proj; New-Hello (Join-Path $proj '01-foundations\hello.py'); "SEED=L1-A project, hello.py only in 01-foundations" }
    'L1-B' { New-Proj; "SEED=L1-B project, no yesterday/today" }
    'L1-C' { New-Proj; New-Item -ItemType Directory -Force (Join-Path $proj 'yesterday') | Out-Null; "SEED=L1-C project with yesterday" }
    'L1-D' { New-Proj; New-Hello (Join-Path $proj '01-foundations\hello.py'); "SEED=L1-D project, hello.py in 01-foundations" }
    'L1-E' { New-Proj; New-Hello (Join-Path $proj '01-foundations\hello.py'); "SEED=L1-E project" }
    'L1-F' { New-Proj; New-Hello (Join-Path $proj '01-foundations\hello.py'); "SEED=L1-F project" }
    'L1-G' { New-Proj; [System.IO.File]::WriteAllText((Join-Path $proj 'hello.py.txt'), "print('hello from a python file')`r`n", $u); "SEED=L1-G hello.py.txt only" }
    'L1-H' { New-Proj; New-Hello (Join-Path $proj 'hello.py'); "SEED=L1-H project, hello.py present" }
    'L1-I' { New-Proj; New-Hello (Join-Path $proj 'hello.py'); "SEED=L1-I project, hello.py present" }
    'L1-J' { Remove-Item -Recurse -Force $proj -ErrorAction SilentlyContinue; "SEED=L1-J no project yet" }
    'L1-K' { "SEED=L1-K none" }
    'L1-L' { "SEED=L1-L none" }
    'L1-M' { "SEED=L1-M none" }
    'L1-N' { New-Proj; "SEED=L1-N project" }
    'L1-O' { Remove-Item -Recurse -Force $proj -ErrorAction SilentlyContinue; "SEED=L1-O no project yet" }
    'L1-P' { New-Proj; "SEED=L1-P project" }
    'L1-Q' { New-Proj; "SEED=L1-Q project, no hello.py" }
    'L1-R' { New-Proj; New-Hello (Join-Path $proj '01-foundations\hello.py'); "SEED=L1-R project" }
    default { "SEED=none" }
  }
}

function New-Proj() {
  $proj = Join-Path $HOME 'data-engineering-course'
  New-Item -ItemType Directory -Force $proj | Out-Null
  Get-ChildItem $proj -Force -ErrorAction SilentlyContinue | Remove-Item -Recurse -Force -ErrorAction SilentlyContinue
  foreach ($d in '00-notes','01-foundations','02-python','03-sql','04-projects','99-scratch') { New-Item -ItemType Directory -Force (Join-Path $proj $d) | Out-Null }
}
function New-Hello($p) {
  [System.IO.File]::WriteAllText($p, "print('hello from a python file')`r`nprint('مرحبا')`r`n", (New-Object System.Text.UTF8Encoding($false)))
}

foreach ($cid in $clipList) {
  if (-not $defs.ContainsKey($cid)) { "SKIP=" + $cid; continue }
  "=== CLIP " + $cid
  # per-clip starting state so the clip's narrative matches what is on screen
  switch ($cid) {
    'PS-A' {
      New-Item -ItemType Directory -Force 'C:\course\01' | Out-Null
      Get-ChildItem 'C:\course\01' -Force | Remove-Item -Recurse -Force -ErrorAction SilentlyContinue
      "SEED=PS-A clean"
    }
    'PS-B' {
      New-Item -ItemType Directory -Force 'C:\course\01\01-foundations' | Out-Null
      $u = New-Object System.Text.UTF8Encoding($false)
      [System.IO.File]::WriteAllText('C:\course\01\01-foundations\hello.py', "print('hello from 01')" + "`n", $u)
      [System.IO.File]::WriteAllText('C:\course\01\hello.py.txt', "print('hello from 01')" + "`n", $u)
      [System.IO.File]::WriteAllText('C:\course\01\01-foundations\hello-cp.py', "print('مرحبا بالعالم')" + "`n", $u)
      "SEED=PS-B files"
    }
    'PS-C' {
      $u = New-Object System.Text.UTF8Encoding($false)
      [System.IO.File]::WriteAllText('C:\course\01\hello.py.txt', "print('hello from 01')" + "`n", $u)
      "SEED=PS-C ext"
    }
    'B-05' { Remove-Item -Recurse -Force (Join-Path $root 'build') -ErrorAction SilentlyContinue; "SEED=B-05 no-build" }
    'B-08' {
      [System.IO.File]::WriteAllText((Join-Path $root 'notes.txt'), "first note`nsecond note`n", (New-Object System.Text.UTF8Encoding($false)))
      New-Item -ItemType Directory -Force (Join-Path $root 'build') | Out-Null
      "SEED=B-08 notes.txt"
    }
    'B-07' {
      [System.IO.File]::WriteAllText((Join-Path $root 'ideas.txt'), "idea one`nidea two`n", (New-Object System.Text.UTF8Encoding($false)))
      New-Item -ItemType Directory -Force (Join-Path $root 'build') | Out-Null
      [System.IO.File]::WriteAllText((Join-Path $root 'build\notes-copy.txt'), "first note`nsecond note`n", (New-Object System.Text.UTF8Encoding($false)))
      "SEED=B-07 ideas+build"
    }
  }
  Seed-L1 $cid
  $rec = Start-Clip $cid
  if (-not $rec) { "CLIP_ABORT=" + $cid; continue }
  Start-Sleep -Seconds 3
  foreach ($cmd in $defs[$cid]) {
    Type-Line $cmd[0] $cmd[1]
    $dw = 500
    if ($cmd.Count -ge 3) { $dw = [int]$cmd[2] }
    Start-Sleep -Milliseconds $dw
  }
  Start-Sleep -Seconds 3
  End-Clip $rec $cid
  $clipPath = Join-Path $outDir ($cid + '.mp4')
  if (-not (Test-Path $clipPath)) { throw ("CLIP_MISSING: " + $cid) }
  $sz = (Get-Item $clipPath).Length
  if ($sz -lt 40000) {
    throw ("CLIP_TOO_SMALL: " + $cid + " bytes=" + $sz + " floor=40000")
  }
  $sceneCount = 0
  try {
    $sceneOut = & $ffmpeg -hide_banner -i $clipPath -vf "select='gt(scene,0.0008)',metadata=print" -an -f null - 2>&1
    $sceneCount = @($sceneOut | Select-String 'pts_time').Count
  } catch { $sceneCount = -1 }
  Write-Host ("CLIP_SCENES=" + $cid + " count=" + $sceneCount)
  if ($sceneCount -ge 0 -and $sceneCount -lt 3) {
    throw ("CLIP_STATIC: " + $cid + " changed_frames=" + $sceneCount + " (nothing moved on screen)")
  }
  "ENDED=" + $cid
}
$produced = @(Get-ChildItem (Join-Path $outDir 'L1-*.mp4') -ErrorAction SilentlyContinue)
if ($produced.Count -lt 18) { throw ("INCOMPLETE: clips=" + $produced.Count + " expected=18") }
foreach ($f in $produced) {
  if ($f.Length -lt 40000) { throw ("CLIP_TOO_SMALL: " + $f.Name + " bytes=" + $f.Length) }
}
"CLIPS_OK=" + $produced.Count
"ALL_DONE"
