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
  $inner = "& '$fontPs'; `$env:Path=`$env:CLEAN_PATH; `$env:PSModulePath=`$env:USERPROFILE+'\Documents\WindowsPowerShell\Modules;'+`$env:ProgramFiles+'\WindowsPowerShell\Modules;'+`$env:SystemRoot+'\system32\WindowsPowerShell\v1.0\Modules'; Remove-Item Env:CLEAN_PATH -ErrorAction SilentlyContinue; $extra`$Host.UI.RawUI.WindowTitle='Course'; Add-Content -Path (Join-Path `$env:GITHUB_WORKSPACE 'out/title-check.txt') -Value ('TITLE=' + `$Host.UI.RawUI.WindowTitle); Set-Location '$proj'; Clear-Host"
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
  $startedAt = Get-Date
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
  if ($proc.HasExited) { throw ("RECORDER_EARLY_EXIT: " + $proc.ExitCode) }
  return @{ proc = $proc; mkv = $mkv; startedAt = $startedAt }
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

# Native INPUT is 40 bytes on x64: the union is sized for MOUSEINPUT,
# even when a record contains a KEYBDINPUT. Fail if Windows rejects it.
Add-Type -ErrorAction Stop -TypeDefinition @'
using System;
using System.ComponentModel;
using System.Runtime.InteropServices;
using System.Threading;
public class CaptureKeys {
  [StructLayout(LayoutKind.Sequential)] public struct KEYBDINPUT { public ushort Vk, Scan; public uint Flags, Time; public UIntPtr ExtraInfo; }
  [StructLayout(LayoutKind.Explicit, Size=40)] public struct INPUT {
    [FieldOffset(0)] public uint Type;
    [FieldOffset(8)] public KEYBDINPUT Key;
  }
  [DllImport("user32.dll", SetLastError=true)] static extern uint SendInput(uint n, INPUT[] records, int cb);
  [DllImport("user32.dll")] static extern IntPtr GetForegroundWindow();
  static void Press(IntPtr target, ushort vk, ushort scan, uint flags) {
    if (GetForegroundWindow() != target) throw new InvalidOperationException("Capture console lost focus");
    INPUT[] a = new INPUT[2];
    a[0].Type = a[1].Type = 1;
    a[0].Key.Vk = a[1].Key.Vk = vk;
    a[0].Key.Scan = a[1].Key.Scan = scan;
    a[0].Key.Flags = flags;
    a[1].Key.Flags = flags | 2;
    if (SendInput(2, a, Marshal.SizeOf(typeof(INPUT))) != 2) throw new Win32Exception(Marshal.GetLastWin32Error(), "SendInput did not queue both events");
  }
  public static void Type(IntPtr target, string text, int delay) {
    if (IntPtr.Size != 8) throw new PlatformNotSupportedException("Capture requires x64");
    foreach (char c in text) { Press(target, 0, c, 4); Thread.Sleep(delay); }
    Thread.Sleep(250);
    Press(target, 13, 0, 0);
  }
}
'@
function Type-Line([string]$t, [int]$d = 30) {
  if ($script:filmHwnd -eq [IntPtr]::Zero) { throw 'HWND_ZERO_BEFORE_TYPING' }
  [void][Stage]::SetForegroundWindow($script:filmHwnd)
  Start-Sleep -Milliseconds 300
  if ([Stage]::GetForegroundWindow() -ne $script:filmHwnd) { throw 'CAPTURE_CONSOLE_NOT_FOREGROUND' }
  try { [CaptureKeys]::Type($script:filmHwnd, $t, $d) } catch { throw ("KEY_INPUT_FAILED: " + $_.Exception.GetBaseException().Message) }
  $script:cmdIx = [int]$script:cmdIx + 1
  if ($script:timingFile) {
    $el = [math]::Round(((Get-Date) - $script:recStart).TotalSeconds, 3)
    ('{{"ix":{0},"at":{1},"cmd":{2}}}' -f $script:cmdIx, $el, ($t | ConvertTo-Json -Compress)) |
      Add-Content -Path $script:timingFile -Encoding UTF8
  }
  Start-Sleep -Milliseconds 700
  Write-Host ("TYPED=" + $t + " HWND=" + $script:filmHwnd + " T=" + [math]::Round(((Get-Date) - $script:recStart).TotalSeconds,2))
}


function Start-BashWindow {
  if (-not $script:usePS) { throw 'Expected a PowerShell take' }
  $stamp = Join-Path $env:TEMP ("capture-hwnd-" + [guid]::NewGuid().ToString('N') + '.txt')
  $bootstrap = @'
$ErrorActionPreference = 'Stop'
Add-Type -TypeDefinition 'using System; using System.Runtime.InteropServices; public class CaptureOwnConsole { [DllImport("kernel32.dll")] public static extern IntPtr GetConsoleWindow(); }'
$h = [CaptureOwnConsole]::GetConsoleWindow()
if ($h -eq [IntPtr]::Zero) { throw 'Own console has no window' }
$Host.UI.RawUI.WindowTitle = 'Course'
$Host.UI.RawUI.BackgroundColor = 'Black'
$Host.UI.RawUI.ForegroundColor = 'Gray'
Clear-Host
[System.IO.File]::WriteAllText('__STAMP__', ([string]$PID + '|' + $h.ToInt64()))
'@
  $bootstrap = $bootstrap.Replace('__STAMP__', $stamp.Replace("'", "''"))
  $encoded = [Convert]::ToBase64String([Text.Encoding]::Unicode.GetBytes($bootstrap))
  $shell = Join-Path $env:SystemRoot 'System32\WindowsPowerShell\v1.0\powershell.exe'
  $p = Start-Process $shell -ArgumentList @('-NoLogo','-NoProfile','-NoExit','-EncodedCommand',$encoded) -WorkingDirectory $repoDir -PassThru -ErrorAction Stop
  $h = [IntPtr]::Zero
  for ($i=0; $i -lt 60; $i++) {
    if ($p.HasExited) { break }
    if (Test-Path -LiteralPath $stamp) {
      $raw = [System.IO.File]::ReadAllText($stamp)
      if ($raw -match '^(\d+)\|(\d+)$' -and [int]$Matches[1] -eq $p.Id) {
        $h = [IntPtr][int64]$Matches[2]
        if ([Stage]::TitleOf($h) -eq 'FILMONLY7') { break }
        $h = [IntPtr]::Zero
      }
    }
    Start-Sleep -Milliseconds 250
  }
  $script:filmHwnd = $h
  if ($h -eq [IntPtr]::Zero) { throw ("NO_OWN_CONSOLE_HANDLE: pid=" + $p.Id) }
  Write-Host ("BASH_HWND=" + $h + " OWN_PID=" + $p.Id)
  Place-Window $h 0 0 1920 1080
  $script:recTarget = 'hwnd=' + $h
  return $p
}

function Start-Clip([string]$id) {
  if ($script:win) { try { Stop-Process -Id $script:win.Id -Force } catch {}; Start-Sleep -Seconds 2 }
  $script:win = Start-BashWindow
  Hide-Stage -keep $script:filmHwnd
  Start-Sleep -Milliseconds 800
  [void][Stage]::SetForegroundWindow($script:filmHwnd)
  Start-Sleep -Milliseconds 600
  $rec = Start-Rec -file (Join-Path $outDir ($id + '.mp4'))
  $script:recStart = $rec.startedAt
  $script:cmdIx = 0
  $script:timingFile = Join-Path $outDir ($id + '-timing.jsonl')
  if (Test-Path $script:timingFile) { Remove-Item $script:timingFile -Force -ErrorAction SilentlyContinue }
  Start-Sleep -Seconds 2
  [void][Stage]::SetForegroundWindow($script:filmHwnd)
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
  [System.IO.File]::WriteAllText($p, "print('hello from a python file')`r`n", (New-Object System.Text.UTF8Encoding($false)))
}

function Prepare-PinnedPythonForOpening {
  $target = Join-Path $env:LOCALAPPDATA 'Programs\Python\Python31411-Capture'
  $exe = Join-Path $target 'python.exe'
  if (-not (Test-Path -LiteralPath $exe)) {
    $installer = Join-Path $env:TEMP 'python-3.14.11-amd64.exe'
    Invoke-WebRequest -UseBasicParsing -ErrorAction Stop -Uri 'https://www.python.org/ftp/python/3.14.11/python-3.14.11-amd64.exe' -OutFile $installer
    $expected = '6151191bc5710e215e92edd214056313415330105e563c8028b78054539dabae'
    if ((Get-FileHash -LiteralPath $installer -Algorithm SHA256).Hash -ne $expected) { throw 'PIN_INSTALLER_INTEGRITY_FAILED' }
    $argsForInstaller = '/quiet InstallAllUsers=0 PrependPath=0 Include_launcher=0 Include_test=0 TargetDir="' + $target + '"'
    $installed = Start-Process $installer -ArgumentList $argsForInstaller -Wait -PassThru -ErrorAction Stop
    if ($installed.ExitCode -ne 0) { throw ("PIN_INSTALL_FAILED: exit=" + $installed.ExitCode) }
  }
  if (-not (Test-Path -LiteralPath $exe)) { throw 'PIN_INSTALL_FAILED: python.exe missing' }
  $version = (& $exe --version | Out-String).Trim()
  if ($LASTEXITCODE -ne 0 -or $version -ne 'Python 3.14.11') { throw ("PIN_VERSION_MISMATCH: " + $version) }
  $oldPath = $env:PATH
  $omit = $false
  try {
    $env:PATH = "$target;$oldPath"
    $resolved = (Get-Command python.exe -CommandType Application -ErrorAction Stop | Select-Object -First 1).Source
    if ($resolved -ne $exe) {
      $omit = $true
      $withoutAliases = @($oldPath -split ';' | Where-Object { $_ -notlike '*\Microsoft\WindowsApps*' }) -join ';'
      $env:PATH = "$target;$withoutAliases"
      $resolved = (Get-Command python.exe -CommandType Application -ErrorAction Stop | Select-Object -First 1).Source
      Write-Host 'ALIAS_POLICY=session PATH omits WindowsApps; no account setting changed'
    } else { Write-Host 'ALIAS_POLICY=prepended pinned interpreter; no alias change needed' }
    if ($resolved -ne $exe) { throw ("PIN_PATH_RESOLUTION_FAILED: " + $resolved) }
  } finally { $env:PATH = $oldPath }
  Write-Host ("PIN_PRECHECK=" + $version + " PATH=" + $target)
  return $omit
}

$validatedTakes = @()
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
  $takeCommands = $defs[$cid]
  if ($cid -eq 'L1-A') {
    $omitAliasPath = Prepare-PinnedPythonForOpening
    $prefix = ,@('$env:PATH = "$env:LOCALAPPDATA\Programs\Python\Python31411-Capture;$env:PATH"',15,1000)
    if ($omitAliasPath) {
      $prefix += ,@('$env:PATH = ($env:PATH -split ";" | Where-Object { $_ -notlike "*\Microsoft\WindowsApps*" }) -join ";"',15,950)
    }
    $prefix += ,@('python --version',20,1700)
    $takeCommands = $prefix + $takeCommands
  }
  $rec = Start-Clip $cid
  if (-not $rec) { throw ("CLIP_ABORT: " + $cid) }
  Start-Sleep -Seconds 3
  foreach ($cmd in $takeCommands) {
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
    if ($LASTEXITCODE -ne 0) { throw 'FFmpeg frame check failed' }
    $sceneCount = @($sceneOut | Select-String 'pts_time').Count
  } catch { $sceneCount = -1 }
  Write-Host ("CLIP_SCENES=" + $cid + " count=" + $sceneCount)
  if ($sceneCount -lt 0) { throw ("FRAME_CHECK_FAILED: " + $cid) }
  if ($sceneCount -lt 3) {
    throw ("CLIP_STATIC: " + $cid + " changed_frames=" + $sceneCount + " (nothing moved on screen)")
  }
  $validatedTakes += $cid
  "ENDED=" + $cid
}
if (!$validatedTakes.Count -or (($validatedTakes -join ',') -ne ($clipList -join ','))) {
  throw ("INCOMPLETE: passed=" + ($validatedTakes -join ',') + " requested=" + ($clipList -join ','))
}
"CLIPS_OK=" + $validatedTakes.Count
"ALL_DONE"
