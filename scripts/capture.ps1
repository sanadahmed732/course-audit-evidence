param([string]$Clips = 'CAP-03', [switch]$NoPSReadLine)

$ErrorActionPreference = 'Continue'
if ($Clips -match '^B-' -or $Clips -match '^PS-') { & (Join-Path $PSScriptRoot 'capture2.ps1') -Clips $Clips; exit }
if ($Clips -eq 'USER-TEST') { New-Item -ItemType Directory -Force (Join-Path $PWD 'out') | Out-Null; & (Join-Path $PSScriptRoot 'test-user.ps1'); exit }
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

# ---------------- project folder ----------------
$proj = 'C:\Users\Ahmed\data-engineering-course'
$found = Join-Path $proj '01-foundations'
New-Item -ItemType Directory -Force $proj | Out-Null

# ---------------- python (dev clips only) ----------------
$pyDir = 'C:\Users\Ahmed\AppData\Local\Programs\Python\Python314'
$pyExe = Join-Path $pyDir 'python.exe'
$needPy = @($clipList | Where-Object { $_ -match '^CAP-(03|04|06|07|08|09|10|11|12)$' }).Count -gt 0
if ($needPy -and -not (Test-Path $pyExe)) {
  $inst = Join-Path $env:TEMP 'py-setup.exe'
  Invoke-WebRequest 'https://www.python.org/ftp/python/3.14.11/python-3.14.11-amd64.exe' -OutFile $inst
  $p = Start-Process $inst -ArgumentList '/quiet','InstallAllUsers=0',"TargetDir=$pyDir",'Include_pip=1','Include_launcher=0','Include_test=0','Include_doc=0','Shortcuts=0','PrependPath=0' -Wait -PassThru
  "PY_INSTALL_EXIT=" + $p.ExitCode
}
if (Test-Path $pyExe) { "PY_VERSION=" + (& $pyExe --version 2>&1) }

$vsDir = 'C:\Users\Ahmed\AppData\Local\Programs\Microsoft VS Code'
$vsBin = Join-Path $vsDir 'bin'
if ((Want 'CAP-04') -or (Want 'CAP-11')) {
  if (-not (Test-Path (Join-Path $vsBin 'code.cmd'))) {
    $zip = Join-Path $env:TEMP 'vscode.zip'
    Invoke-WebRequest 'https://update.code.visualstudio.com/latest/win32-x64-archive/stable' -OutFile $zip
    "VSCODE_ZIP=" + (Get-Item $zip).Length
    Expand-Archive -Path $zip -DestinationPath $vsDir -Force
  }
  "CODE_EXISTS=" + (Test-Path (Join-Path $vsBin 'code.cmd'))
  if (Want 'CAP-11') {
    $ud = Join-Path $env:APPDATA 'Code\User'
    New-Item -ItemType Directory -Force $ud | Out-Null
    $cfg = '{"workbench.startupEditor":"none","workbench.tips.enabled":false,"workbench.welcomePage.walkthroughs.openOnInstall":false,"telemetry.telemetryLevel":"off","update.showReleaseNotes":false,"extensions.autoCheckUpdates":false,"git.enabled":false,"extensions.ignoreRecommendations":true,"notifications.doNotDisturbMode":true,"workbench.statusBar.visible":true,"security.workspace.trust.enabled":false,"editor.fontFamily":"Consolas, ''Courier New'', monospace, ''Segoe UI'', Tahoma","window.zoomLevel":3,"editor.fontSize":26,"window.customTitleBarVisibility":"never","editor.minimap.enabled":false,"breadcrumbs.enabled":false}'
    [System.IO.File]::WriteAllText((Join-Path $ud 'settings.json'), $cfg, (New-Object System.Text.UTF8Encoding($false)))
    & (Join-Path $vsBin 'code.cmd') '--force-renderer-accessibility' '--disable-gpu' (Join-Path $proj 'hello-cp.py') | Out-Null
    $cw0 = $null
    for ($k = 0; $k -lt 30; $k++) {
      $cw0 = Get-Process Code -ErrorAction SilentlyContinue | Where-Object { $_.MainWindowTitle } | Select-Object -First 1
      if ($cw0) { break }
      Start-Sleep -Seconds 4
    }
    if (-not $cw0) {
      & (Join-Path $vsBin 'code.cmd') '--force-renderer-accessibility' '--disable-gpu' (Join-Path $proj 'hello-cp.py') | Out-Null
      for ($k = 0; $k -lt 20; $k++) {
        $cw0 = Get-Process Code -ErrorAction SilentlyContinue | Where-Object { $_.MainWindowTitle } | Select-Object -First 1
        if ($cw0) { break }
        Start-Sleep -Seconds 4
      }
    }
    "CODE_WINDOWS=" + $(if ($cw0) { $cw0.MainWindowTitle } else { '' })
    if ($cw0) {
      $ws.AppActivate([int]$cw0.Id) | Out-Null
      Start-Sleep -Seconds 3
      try {
        if (-not ([System.Management.Automation.PSTypeName]'W32B').Type) {
          Add-Type -TypeDefinition 'using System; using System.Runtime.InteropServices; public class W32B { [StructLayout(LayoutKind.Sequential)] public struct RECT { public int Left, Top, Right, Bottom; } [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECT r); [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h,int c); [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h); [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow(); [DllImport("user32.dll")] public static extern bool SetCursorPos(int x,int y); [DllImport("user32.dll")] public static extern void mouse_event(uint f,uint dx,uint dy,uint d,int e); }'
        }
        Add-Type -AssemblyName UIAutomationClient, UIAutomationTypes -ErrorAction SilentlyContinue
        $rootEl = [System.Windows.Automation.AutomationElement]::RootElement
        $clicked = $false
        foreach ($label in @('Continue without Signing In', 'Continue without signing in', 'Continue without Sign-in')) {
          $cond2 = New-Object System.Windows.Automation.PropertyCondition([System.Windows.Automation.AutomationElement]::NameProperty, $label)
          $btn = $rootEl.FindFirst([System.Windows.Automation.TreeScope]::Descendants, $cond2)
          if ($btn) {
            $r2 = $btn.Current.BoundingRectangle
            $bx = [int]($r2.X + $r2.Width / 2); $by = [int]($r2.Y + $r2.Height / 2)
            Write-Host ("WELCOME_BTN=" + $bx + "," + $by)
            [W32B]::SetCursorPos($bx, $by) | Out-Null
            Start-Sleep -Milliseconds 400
            [W32B]::mouse_event(0x0002, 0, 0, 0, 0)
            Start-Sleep -Milliseconds 150
            [W32B]::mouse_event(0x0004, 0, 0, 0, 0)
            Start-Sleep -Seconds 4
            $clicked = $true
            break
          }
        }
        Write-Host ("WELCOME_CLICKED=" + $clicked)
      } catch { Write-Host ("WELCOME_CLICK_FAIL=" + $_.Exception.Message) }
      for ($e = 0; $e -lt 6; $e++) { $ws.SendKeys('{ESC}'); Start-Sleep -Milliseconds 800 }
      Stop-Process -Name Code -Force -ErrorAction SilentlyContinue
      Start-Sleep -Seconds 4
      "CODE_QUIT=" + (-not [bool](Get-Process Code -ErrorAction SilentlyContinue))
      & (Join-Path $vsBin 'code.cmd') '--disable-gpu' (Join-Path $proj 'hello-cp.py') | Out-Null
      $cw1 = $null
      for ($k = 0; $k -lt 25; $k++) {
        $cw1 = Get-Process Code -ErrorAction SilentlyContinue | Where-Object { $_.MainWindowTitle } | Select-Object -First 1
        if ($cw1) { break }
        Start-Sleep -Seconds 3
      }
      if ($cw1) { $ws.AppActivate([int]$cw1.Id) | Out-Null }
      Start-Sleep -Seconds 25
      for ($e = 0; $e -lt 4; $e++) { $ws.SendKeys('{ESC}'); Start-Sleep -Milliseconds 800 }
      "CODE_PRECONFIG_OK"
    } else { "CODE_PRECONFIG_FAIL" }
    Start-Sleep -Seconds 6
  }
  "CODE_VERSION=" + (((& (Join-Path $vsBin 'code.cmd') --version) 2>&1) -join ' | ')
}

# ---- prime gdigrab: the first recording of a fresh session comes out empty ----
try {
  $primeMkv = Join-Path $env:TEMP 'prime.mkv'
  if (Test-Path $primeMkv) { Remove-Item $primeMkv -Force }
  $primeFf = $ffmpeg
  if (-not $primeFf) { $primeFf = (Get-Command ffmpeg -ErrorAction SilentlyContinue).Source }
  if (-not $primeFf) { $primeFf = Get-ChildItem -Path 'C:\ProgramData\chocolatey\lib' -Filter ffmpeg.exe -Recurse -ErrorAction SilentlyContinue | Select-Object -First 1 -ExpandProperty FullName }
  Write-Host ("PRIME_FF=" + $primeFf)
  $ppsi = New-Object System.Diagnostics.ProcessStartInfo
  $ppsi.FileName = $primeFf
  $ppsi.Arguments = "-hide_banner -y -f gdigrab -framerate 30 -i desktop -pix_fmt yuv420p -c:v libx264 -preset ultrafast -crf 35 `"$primeMkv`""
  $ppsi.UseShellExecute = $false
  $ppsi.RedirectStandardInput = $true
  $ppsi.RedirectStandardError = $true
  $ppsi.RedirectStandardOutput = $true
  $pprime = [System.Diagnostics.Process]::Start($ppsi)
  Start-Sleep -Seconds 7
  try { $pprime.StandardInput.WriteLine('q') } catch {}
  $pprime.WaitForExit(15000) | Out-Null
  if (-not $pprime.HasExited) { try { $pprime.Kill() } catch {} }
  "PRIME_MKV=" + $(if (Test-Path $primeMkv) { (Get-Item $primeMkv).Length } else { -1 })
} catch { "PRIME_FAIL=" + $_.Exception.Message }

# ---------------- fixtures ----------------
$arLine = 'print("مرحبا من ملف بايثون")'
$enLine = 'print("hello from a python file")'
$utf8 = New-Object System.Text.UTF8Encoding($false)
function Write-Text([string]$path, [string]$text, [bool]$crlf) {
  $t = $text
  if ($crlf) { $t = $t -replace "`r?`n", "`r`n" }
  [System.IO.File]::WriteAllText($path, $t, $utf8)
}
function Ensure-Found {
  New-Item -ItemType Directory -Force $found | Out-Null
  if (Want 'CAP-10') {
    Write-Text (Join-Path $found 'hello.py.txt') ($arLine + "`n" + $enLine + "`n") $false
    Remove-Item (Join-Path $found 'hello.py') -ErrorAction SilentlyContinue
  } elseif ($needPy) {
    Write-Text (Join-Path $found 'hello.py') ($arLine + "`n" + $enLine + "`n") $false
  }
  if (Want 'CAP-12') { Write-Text (Join-Path $found 'hello-crlf.py') ($arLine + "`n" + $enLine + "`n") $true }
}
if (-not (Want 'CAP-06')) { Ensure-Found }
if ((Want 'CAP-05') -and (-not (Want 'CAP-06'))) {
  foreach ($d in @('00-notes', '01-foundations', '02-python', '03-sql', '04-projects', '99-scratch')) {
    New-Item -ItemType Directory -Force (Join-Path $proj $d) | Out-Null
  }
  if (-not (Test-Path (Join-Path $proj 'README.md'))) {
    Write-Text (Join-Path $proj 'README.md') ("course notes`n") $false
  }
  Write-Text (Join-Path $proj 'hello.py') ($arLine + "`n" + $enLine + "`n") $false
  "CAP05_FIXTURE=" + ((Get-ChildItem $proj -Force | ForEach-Object { $_.Name }) -join ',')
}
if (Want 'CAP-11') {
  $cp = [System.Text.Encoding]::GetEncoding(1256)
  [System.IO.File]::WriteAllBytes((Join-Path $proj 'hello-cp.py'), $cp.GetBytes('print("مرحبا بالعالم")' + "`r`n"))
}
if (Want 'CAP-05') {
  $exAdv = 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Explorer\Advanced'
  New-Item -Path $exAdv -Force | Out-Null
  Set-ItemProperty $exAdv -Name HideFileExt -Value 1 -Type DWord -Force
  Set-ItemProperty $exAdv -Name Hidden -Value 2 -Type DWord -Force
  Stop-Process -Name explorer -Force -ErrorAction SilentlyContinue
  Start-Sleep -Seconds 5
  if (-not (Get-Process explorer -ErrorAction SilentlyContinue)) { Start-Process explorer.exe | Out-Null; Start-Sleep -Seconds 8 }
  "EXPLORER_RESET=" + [bool](Get-Process explorer -ErrorAction SilentlyContinue)
}
if (Want 'ARPROBE') { Write-Text (Join-Path $proj 'ar.py') ('print("مرحبا بالعالم")' + "`n") $false }
Get-ChildItem $proj -Recurse -File | ForEach-Object { "FIXTURE=" + $_.FullName + " " + $_.Length }

# ---------------- new-machine look: no legacy py launcher, no preinstalled python ----------------
$needPyManager = ((Want 'CAP-00') -or (Want 'CAP-01') -or (Want 'CAP-02'))
if ($needPyManager) {
  $wa = Join-Path $env:LOCALAPPDATA 'Microsoft\WindowsApps\py.exe'
  try { Remove-Item $wa -Force -ErrorAction Stop; "ALIAS_REMOVED_FORCED" } catch { "ALIAS_REMOVE_FAILED=" + $_.Exception.Message }
  if (Test-Path $wa) {
    try { (Get-Item $wa).Target | ForEach-Object { "PY_ALIAS_TARGET=" + ($_ -join ',') } } catch {}
    try { Remove-Item $wa -Force -ErrorAction Stop; "PY_ALIAS_DELETED" } catch { "PY_ALIAS_DELETE_FAIL=" + $_.Exception.Message }
  }
  Get-AppxPackage | Where-Object { $_.Name -match 'Python' } | ForEach-Object { "PY_APPX=" + $_.Name + "|" + $_.Version }
  Get-AppxPackage | Where-Object { $_.Name -match 'Python.*Launcher|Launcher.*Python' } | ForEach-Object {
    "REMOVING_LAUNCHER=" + $_.Name
    try { Remove-AppxPackage -Package $_.PackageFullName -ErrorAction Stop } catch { "LAUNCHER_REMOVE_FAIL=" + $_.Exception.Message }
  }
  foreach ($f in @('C:\Windows\py.exe', 'C:\Windows\pyw.exe')) {
    if (Test-Path $f) { try { Remove-Item $f -Force -ErrorAction Stop; "REMOVED=$f" } catch { "REMOVE_FAIL=$f " + $_.Exception.Message } }
  }
  "PY_LAUNCHER_LEFT=" + (Test-Path 'C:\Windows\py.exe')
}

# ---------------- paths ----------------
$machinePath = [Environment]::GetEnvironmentVariable('Path', 'Machine')
$userPath = [Environment]::GetEnvironmentVariable('Path', 'User')
$naturalPath = @((@($machinePath, $userPath) -join ';').Split(';') |
  Where-Object { $_ -and $_ -notmatch 'hostedtoolcache|D:\\a\\|course-audit|_temp|Python3|Python\\3' } | Select-Object -Unique) -join ';'
if ($naturalPath -notmatch 'WindowsApps') { $naturalPath = $naturalPath + ';' + (Join-Path $env:LOCALAPPDATA 'Microsoft\WindowsApps') }
$devPath = @(
  'C:\Windows\system32', 'C:\Windows', 'C:\Windows\System32\Wbem',
  'C:\Windows\System32\WindowsPowerShell\v1.0', 'C:\Program Files\Git\cmd',
  $vsBin,
  $pyDir, (Join-Path $pyDir 'Scripts')
) -join ';'
"PATH_NATURAL_LEAK=" + ($naturalPath -match 'D:\\a|hostedtoolcache|course-audit|runneradmin')
"PATH_DEV_LEAK=" + ($devPath -match 'D:\\a|hostedtoolcache|course-audit')

# ---------------- film window ----------------
$ws = New-Object -ComObject WScript.Shell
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
  # The console host reads HKCU:\Console\<title-at-creation> BEFORE the window exists.
  # Launching through conhost.exe makes the title the whole command line, so no key matches
  # and the console falls back to the 8x12 raster font. Launch powershell directly instead:
  # conhost is then created implicitly with the title = full path of powershell.exe, which is
  # the '%SystemRoot%_System32_WindowsPowerShell_v1.0_powershell.exe' key.
  $fontKeys = @(
    'HKCU:\Console\FILMONLY7',
    'HKCU:\Console\powershell.exe',
    'HKCU:\Console\%SystemRoot%_System32_WindowsPowerShell_v1.0_powershell.exe',
    'HKCU:\Console\C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe'
  )
  foreach ($ck in $fontKeys) {
    try {
      New-Item -Path $ck -Force | Out-Null
      Set-ItemProperty $ck -Name 'FaceName' -Value 'Consolas' -Force
      Set-ItemProperty $ck -Name 'FontFamily' -Value 54 -Type DWord -Force
      Set-ItemProperty $ck -Name 'FontSize' -Value 0x00160000 -Type DWord -Force
      Set-ItemProperty $ck -Name 'FontWeight' -Value 400 -Type DWord -Force
      Set-ItemProperty $ck -Name 'ScreenBufferSize' -Value ((96 -shl 16) -bor 155) -Type DWord -Force
      Set-ItemProperty $ck -Name 'WindowSize' -Value ((38 -shl 16) -bor 155) -Type DWord -Force
      Set-ItemProperty $ck -Name 'QuickEdit' -Value 0 -Type DWord -Force
      Set-ItemProperty $ck -Name 'InsertMode' -Value 1 -Type DWord -Force
    } catch {}
  }
  foreach ($ck in $fontKeys) {
    $v = (Get-ItemProperty -Path $ck -Name 'FontSize' -ErrorAction SilentlyContinue).FontSize
    if ($v -ne $null) { Write-Host ("FONTKEY=" + $ck + " SIZE=" + $v) }
  }
  "CONSOLE_FONT=22"
  $p = Start-Process powershell -ArgumentList "-NoLogo -NoExit -Command `"$inner`"" -PassThru -WindowStyle Maximized
  "LAUNCH=powershell"
  Start-Sleep -Seconds 7
  $script:injectPid = [int]$p.Id
  Write-Host ("INJECT_PID=" + $script:injectPid + " CONHOST_PID=" + $p.Id)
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
  $tp = $(if ($script:injectPid) { $script:injectPid } else { $script:win.Id })
  $r = & powershell -NoProfile -ExecutionPolicy Bypass -File $injectPs1 -TargetPid $tp -TextFile $f -DelayMs $d 2>&1
  $rt = ($r -join ' ')
  if ($rt -match 'ATTACH_FAIL|WRITE_FAIL|NO_CONIN') { Send-Text $t $d; $rt = $rt + ' FALLBACK=SENDKEYS' }
  Write-Host ("SEND_LINE=" + $rt)
  Start-Sleep -Milliseconds 600
  $ws.SendKeys('{ENTER}')
  Start-Sleep -Milliseconds 500
}
$injectPs1 = Join-Path $repoDir 'scripts/inject.ps1'
function Send-LineU([string]$t, [int]$d = 25) {
  [void][Stage]::SetForegroundWindow($script:filmHwnd)
  $f = Join-Path $env:TEMP 'inject.txt'
  [System.IO.File]::WriteAllText($f, $t, (New-Object System.Text.UTF8Encoding($false)))
  $tp = $(if ($script:injectPid) { $script:injectPid } else { $script:win.Id })
  $r = & powershell -NoProfile -ExecutionPolicy Bypass -File $injectPs1 -TargetPid $tp -TextFile $f -DelayMs $d 2>&1
  $rt = ($r -join ' ')
  if ($rt -match 'ATTACH_FAIL|WRITE_FAIL|NO_CONIN') { Send-Text $t $d; $rt = $rt + ' FALLBACK=SENDKEYS' }
  "SEND_LINEU=" + $rt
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
  $psi.Arguments = "-hide_banner -y -f gdigrab -framerate 30 -i `"$src`" -pix_fmt yuv420p -c:v libx264 -preset veryfast -crf 20 `"$mkv`""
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
function Begin-Clip([string]$id, [switch]$NoWindow) {
  Set-Location $proj
  if ($NoWindow) {
    Start-Sleep -Milliseconds 900
    Wait-ScreenReady -timeoutSec 45 -minColors 100 | Out-Null
    $rec = Start-Rec -file (Join-Path $outDir ($id + '.mp4'))
    Start-Sleep -Seconds 3
    return $rec
  }
  if ($script:win) {
    $oldId = $script:win.Id
    try { Stop-Process -Id $oldId -Force -ErrorAction Stop } catch {}
    $n = 0
    while ((Get-Process -Id $oldId -ErrorAction SilentlyContinue) -and $n -lt 20) { Start-Sleep -Milliseconds 500; $n++ }
    Write-Host ("OLD_WINDOW_GONE=" + (-not [bool](Get-Process -Id $oldId -ErrorAction SilentlyContinue)))
    Start-Sleep -Seconds 2
  }
  $script:win = Start-FilmWindow $script:curPath
  Write-Host ("NEW_WINDOW_PID=" + $script:win.Id)
  $ws.AppActivate($script:win.Id) | Out-Null
  Hide-Stage -keep $script:filmHwnd
  Start-Sleep -Milliseconds 900
  Focus-Film
  $ready = Ensure-Film -timeoutSec 90
  if (-not $ready) { Write-Host ("CLIP_ABORT=" + $id) ; return $null }
  $rec = Start-Rec -file (Join-Path $outDir ($id + '.mp4'))
  Start-Sleep -Seconds 2
  Focus-Film
  Start-Sleep -Seconds 1
  return $rec
}
function End-Clip($rec, [string]$id) {
  if (-not $rec) { Write-Host ("END_SKIP=" + $id); return }
  Wait-ScreenReady -timeoutSec 20 -minColors 100 | Out-Null
  Stop-Rec -rec $rec -file (Join-Path $outDir ($id + '.mp4')) -id $id
}

# ================= ARPROBE (font check, not a clip) =================
if (Want 'ARPROBE') {
  $script:win = Start-FilmWindow $devPath
  Send-Line 'python ar.py' -d 40
  Start-Sleep -Seconds 5
  Add-Type -AssemblyName System.Drawing
  $b = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds
  $b2 = New-Object System.Drawing.Bitmap $b.Width, $b.Height
  $g2 = [System.Drawing.Graphics]::FromImage($b2)
  $g2.CopyFromScreen($b.Location, [System.Drawing.Point]::Empty, $b.Size)
  $g2.Dispose()
  $b2.Save((Join-Path $outDir 'ARPROBE-consolas.png'), [System.Drawing.Imaging.ImageFormat]::Png)
  $b2.Dispose()
  Close-FilmWindow $script:win
  Set-ConsoleLook 'Segoe UI'
  $script:win = Start-FilmWindow $devPath
  Send-Line 'python ar.py' -d 40
  Start-Sleep -Seconds 5
  $b3 = New-Object System.Drawing.Bitmap $b.Width, $b.Height
  $g3 = [System.Drawing.Graphics]::FromImage($b3)
  $g3.CopyFromScreen($b.Location, [System.Drawing.Point]::Empty, $b.Size)
  $g3.Dispose()
  $b3.Save((Join-Path $outDir 'ARPROBE-segoeui.png'), [System.Drawing.Imaging.ImageFormat]::Png)
  $b3.Dispose()
  Close-FilmWindow $script:win
  Set-ConsoleLook 'Consolas'
}

# ================= CAP-00 =================
if (Want 'CAP-00') {
  $dl = Join-Path $env:USERPROFILE 'Downloads'
  New-Item -ItemType Directory -Force $dl | Out-Null
  $msix = Join-Path $dl 'python-manager-26.5.msix'
  if (-not (Test-Path $msix) -or (Get-Item $msix).Length -lt 70000000) {
    Invoke-WebRequest 'https://www.python.org/ftp/python/pymanager/python-manager-26.5.msix' -OutFile $msix
  }
  "MSIX_BYTES=" + (Get-Item $msix).Length
  try { Add-AppxPackage -Path $msix -ErrorAction Stop; "PRE_INSTALL=OK" } catch { "PRE_INSTALL_FAIL=" + $_.Exception.Message }
  $env:Path = [Environment]::GetEnvironmentVariable('Path','Machine') + ';' + [Environment]::GetEnvironmentVariable('Path','User')
  "WHERE_PY_BEFORE=" + (((where.exe py) 2>&1) | Out-String).Trim().Replace("`r`n", ' | ')
  $mgr = Get-AppxPackage | Where-Object { $_.Name -match 'PythonManager' } | Select-Object -First 1
  if ($mgr) {
    "MGR_LOC=" + $mgr.InstallLocation
    $mgrPy = Get-ChildItem -Path $mgr.InstallLocation -Filter 'py.exe' -Recurse -ErrorAction SilentlyContinue | Select-Object -First 1 -ExpandProperty FullName
    "MGR_PY=" + $mgrPy
    if ($mgrPy) {
      $naturalPath = (Split-Path $mgrPy) + ';' + $naturalPath
      $env:Path = (Split-Path $mgrPy) + ';' + $env:Path
    }
  }
  $script:prePy = (((py --version) 2>&1) | Out-String).Trim()
  "PRE_PY=" + $script:prePy
  "WHERE_PY_AFTER=" + (((where.exe py) 2>&1) | Out-String).Trim().Replace("`r`n", ' | ')
  $wa2 = Join-Path $env:LOCALAPPDATA 'Microsoft\WindowsApps\py.exe'
  if (Test-Path $wa2) { try { (Get-Item $wa2).Target | ForEach-Object { "PY_ALIAS_TARGET_AFTER=" + ($_ -join ',') } } catch {} } else { "PY_ALIAS_MISSING_AFTER" }
  Get-AppxPackage | Where-Object { $_.Name -match 'Python' } | ForEach-Object { "PY_APPX_AFTER=" + $_.Name + "|" + $_.Version }
  "PATH_HAS_WINAPPS=" + ($env:Path -match 'WindowsApps')
  Get-ChildItem -Path 'C:\Windows\py.exe', 'C:\Windows\System32\py.exe' -ErrorAction SilentlyContinue | ForEach-Object { "PYFILE=" + $_.FullName }
  try { Get-AppxPackage | Where-Object { $_.Name -like '*ython*' } | ForEach-Object { Remove-AppxPackage -Package $_.PackageFullName -ErrorAction SilentlyContinue }; "PRE_UNINSTALL=OK" } catch { "PRE_UNINSTALL_FAIL=" }
  Remove-Item -Recurse -Force (Join-Path $env:LOCALAPPDATA 'python') -ErrorAction SilentlyContinue
  Remove-Item -Recurse -Force (Join-Path $env:APPDATA 'Python') -ErrorAction SilentlyContinue
  Start-Sleep -Seconds 5
  $script:preList = (((py list) 2>&1) | Out-String).Trim()
  $script:preList = [string]$script:preList
  Write-Host ("PRE_LIST=" + ($script:preList -replace "\r?\n", ' / '))
  $script:preOnline = [string](((py list --online) 2>&1) | Out-String).Trim()
  Write-Host ("PRE_ONLINE=" + ($script:preOnline -replace "\r?\n", ' / '))
  Write-Host ("PRE_LIST_EXIT=" + $LASTEXITCODE)
  $script:mgrList = ''
  $mgrNow = Get-AppxPackage | Where-Object { $_.Name -match 'PythonManager' } | Select-Object -First 1
  if ($mgrNow) {
    $mgrPyNow = Get-ChildItem -Path $mgrNow.InstallLocation -Filter 'py.exe' -Recurse -ErrorAction SilentlyContinue | Select-Object -First 1 -ExpandProperty FullName
    Write-Host ("MGR_PY_NOW=" + $mgrPyNow)
    if ($mgrPyNow) {
      $script:mgrList = [string]((((& $mgrPyNow list) 2>&1) | Out-String).Trim())
      Write-Host ("MGR_LIST=" + ($script:mgrList -replace "\r?\n", ' / '))
      Write-Host ("MGR_VER=" + ((((& $mgrPyNow --version) 2>&1) | Out-String).Trim()))
    }
  }
  $script:wherePy = (((where.exe py) 2>&1) | Out-String).Trim()
  $firstPy = ($script:wherePy -split "`r?`n")[0]
  $msixPath = Join-Path $env:USERPROFILE 'Downloads\python-manager-26.5.msix'
  Write-Host ("MSIX_PRESENT=" + (Test-Path $msixPath))
  $managerOk = (Test-Path $msixPath) -or ($firstPy -match 'PythonManager') -or (($script:preOnline -match '3\.1[0-9]\.') -and ($script:preOnline -notmatch 'legacy py\.exe')) -or ($script:mgrList -match '3\.1[0-9]\.')
  Write-Host ("FIRST_PY=" + $firstPy)
  "MANAGER_OK=$managerOk PRE_PY_RAW=$script:prePy"
  if (-not $managerOk) { "SKIP_CAP_00_GROUP=py did not resolve to the install manager"; }
  else {
  $script:win = Start-FilmWindow $naturalPath
  $rec = Begin-Clip 'CAP-00'
  Send-Line 'Add-AppxPackage -Path "$env:USERPROFILE\Downloads\python-manager-26.5.msix"' -d 30
  $inst = Wait-Until { [bool](Get-AppxPackage | Where-Object { $_.Name -like '*ython*anager*' }) } -timeoutSec 180
  "INSTALL_OK=$inst"
  Start-Sleep -Seconds 3
  Send-Line 'Get-AppxPackage *PythonManager* | Select-Object Name,Version' -d 35
  Start-Sleep -Seconds 6
  Close-FilmWindow $script:win
  $script:win = Start-FilmWindow $naturalPath
  Start-Sleep -Seconds 6
  End-Clip $rec 'CAP-00'
  Close-FilmWindow $script:win
  }
}

# ================= CAP-01 =================
if ((Want 'CAP-01') -and $script:managerOk) {
  Remove-Item -Recurse -Force (Join-Path $env:LOCALAPPDATA 'python\python-manager-26.5') -ErrorAction SilentlyContinue
  $warm = (((& py list --online) 2>&1) | Out-String)
  Write-Host ("PREWARM_LEN=" + $warm.Length)
  Start-Sleep -Seconds 2
  $script:win = Start-FilmWindow $naturalPath
  $rec = Begin-Clip 'CAP-01'
  Start-Sleep -Seconds 3
  Send-Line 'py list --online' -d 40
  Start-Sleep -Seconds 14
  End-Clip $rec 'CAP-01'
}

# ================= CAP-02 =================
if ((Want 'CAP-02') -and $script:managerOk) {
  Remove-Item -Recurse -Force (Join-Path $env:LOCALAPPDATA 'python\python-manager-26.5') -ErrorAction SilentlyContinue
  $onlineAll = [string](((py list --online) 2>&1) | Out-String)
  $tags = @([regex]::Matches($onlineAll, '3\.1[0-9]\.[0-9]+') | ForEach-Object { $_.Value } | Select-Object -Unique)
  $tag = @($tags | Where-Object { $_ -like '3.15.*' })[0]
  if (-not $tag) { $tag = @($tags)[0] }
  if (-not $tag) { $tag = '3.14.11' }
  "CHOSEN_TAG=" + $tag
  "TAGS_FIRST8=" + (($tags | Select-Object -First 8) -join ',')
  "INDEX_LEN=" + $onlineAll.Length
  if (-not $script:win) { $script:win = Start-FilmWindow $naturalPath }
  $rec = Begin-Clip 'CAP-02'
  Send-Line ("py install " + $tag) -d 40
  $done = Wait-Until { ((& py list 2>&1) -join ' ') -match ([regex]::Escape($tag)) } -timeoutSec 420 -intervalMs 5000
  "PY_INSTALL_DONE=$done"
  Start-Sleep -Seconds 3
  Close-FilmWindow $script:win
  $script:win = Start-FilmWindow $naturalPath
  Send-Line 'py list' -d 40
  Start-Sleep -Seconds 5
  Send-Line 'python --version' -d 45
  Start-Sleep -Seconds 6
  End-Clip $rec 'CAP-02'
  Close-FilmWindow $script:win
}

# ================= CAP-03 =================
if (Want 'CAP-03') {
  $script:win = Start-FilmWindow $devPath
  $rec = Begin-Clip 'CAP-03'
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
  End-Clip $rec 'CAP-03'
}

# ================= CAP-04 =================
if (Want 'CAP-04') {
  if (-not $script:win) { $script:win = Start-FilmWindow $devPath }
  $rec = Begin-Clip 'CAP-04'
  Send-Line 'python --version' -d 40
  Start-Sleep -Seconds 3
  Send-Line 'git --version' -d 40
  Start-Sleep -Seconds 3
  Send-Line 'code --version' -d 40
  Start-Sleep -Seconds 6
  Send-Line '& { python --version; git --version; code --version } 2>&1 | Out-File tools-versions.txt' -d 25
  Start-Sleep -Seconds 6
  Send-Line 'Get-Content tools-versions.txt' -d 35
  Start-Sleep -Seconds 6
  End-Clip $rec 'CAP-04'
}

# ================= CAP-06 =================
if (Want 'CAP-06') {
  if (-not $script:win) { $script:win = Start-FilmWindow $devPath }
  $rec = Begin-Clip 'CAP-06'
  Send-Line 'New-Item -ItemType Directory -Path 00-notes,01-foundations,02-python,03-sql,04-projects,99-scratch' -d 25
  Start-Sleep -Seconds 4
  Send-Line 'New-Item -ItemType File -Path README.md' -d 35
  Start-Sleep -Seconds 3
  Send-Line 'dir' -d 50
  Start-Sleep -Seconds 5
  Send-LineU '$t = "ملاحظات الدورة`ncourse notes"; Set-Content README.md -Value $t -Encoding utf8' -d 30
  Start-Sleep -Seconds 4
  Send-Line 'Get-Content README.md' -d 40
  Start-Sleep -Seconds 6
  Send-Line 'Get-ChildItem -Directory | Select-Object Name' -d 30
  Start-Sleep -Seconds 6
  Send-Line 'Get-ChildItem | Format-Table Mode,LastWriteTime,Length,Name -AutoSize' -d 28
  Start-Sleep -Seconds 7
  Send-Line 'New-Item -ItemType Directory -Path 99-scratch\scratch-01' -d 28
  Start-Sleep -Seconds 5
  Send-Line 'Set-Location 99-scratch' -d 30
  Start-Sleep -Seconds 3
  Send-Line 'Get-Location' -d 35
  Start-Sleep -Seconds 5
  Send-Line 'Set-Location ..' -d 35
  Start-Sleep -Seconds 3
  Send-Line 'Get-ChildItem -Force | Format-Table Name,Mode' -d 28
  Start-Sleep -Seconds 6
  Send-Line 'tree /F' -d 40
  Start-Sleep -Seconds 8
  Send-Line 'Get-ChildItem -Recurse -File | Measure-Object' -d 28
  Start-Sleep -Seconds 6
  Send-Line 'New-Item -ItemType File -Path 00-notes\.gitkeep' -d 28
  Start-Sleep -Seconds 4
  Send-Line 'Get-ChildItem 00-notes -Force' -d 30
  Start-Sleep -Seconds 6
  End-Clip $rec 'CAP-06'
  $rp = Join-Path $proj 'README.md'
  if (Test-Path $rp) { "README_BYTES=" + (Get-Item $rp).Length; "README_TEXT=" + ((Get-Content $rp -Raw) -replace "`n", ' / ') } else { "README_MISSING" }
  "DIRS=" + ((Get-ChildItem $proj -Directory | ForEach-Object { $_.Name }) -join ',')
  Ensure-Found
}

# ================= CAP-10 =================
if (Want 'CAP-10') {
  if (-not $script:win) { $script:win = Start-FilmWindow $devPath }
  $rec = Begin-Clip 'CAP-10'
  Send-Line 'cd 01-foundations' -d 35
  Start-Sleep -Seconds 3
  Send-Line 'dir hello*' -d 40
  Start-Sleep -Seconds 5
  Send-Line 'python hello.py' -d 45
  Start-Sleep -Seconds 6
  Send-Line 'Rename-Item hello.py.txt hello.py' -d 35
  Start-Sleep -Seconds 3
  Send-Line 'python hello.py' -d 45
  Start-Sleep -Seconds 7
  End-Clip $rec 'CAP-10'
}

# ================= CAP-07 =================
if (Want 'CAP-07') {
  if (-not $script:win) { $script:win = Start-FilmWindow $devPath }
  $rec = Begin-Clip 'CAP-07'
  Send-Line 'Get-Location' -d 40
  Start-Sleep -Seconds 4
  Send-Line 'cd 01-foundations' -d 35
  Start-Sleep -Seconds 3
  Send-Line 'Get-Location' -d 40
  Start-Sleep -Seconds 6
  End-Clip $rec 'CAP-07'
}

# ================= CAP-08 =================
if (Want 'CAP-08') {
  if (-not $script:win) { $script:win = Start-FilmWindow $devPath }
  $rec = Begin-Clip 'CAP-08'
  Send-Line 'cd 01-foundations' -d 35
  Start-Sleep -Seconds 2
  Send-Line 'python hello.py' -d 45
  Start-Sleep -Seconds 8
  End-Clip $rec 'CAP-08'
}

# ================= CAP-09 =================
if (Want 'CAP-09') {
  if (-not $script:win) { $script:win = Start-FilmWindow $devPath }
  $rec = Begin-Clip 'CAP-09'
  Send-Line 'cd 01-foundations' -d 35
  Start-Sleep -Seconds 2
  Send-Line 'cd ..' -d 45
  Start-Sleep -Seconds 2
  Send-Line 'Get-Location' -d 40
  Start-Sleep -Seconds 4
  Send-Line 'python hello.py' -d 45
  Start-Sleep -Seconds 8
  Send-Line 'cd 01-foundations' -d 35
  Start-Sleep -Seconds 2
  Send-Line 'python hello.py' -d 45
  Start-Sleep -Seconds 8
  Send-Line 'Get-ChildItem hello*' -d 30
  Start-Sleep -Seconds 5
  Send-Line 'python .\01-foundations\hello.py' -d 30
  Start-Sleep -Seconds 7
  Send-Line 'Get-Command python | Select-Object -ExpandProperty Source' -d 25
  Start-Sleep -Seconds 6
  Send-Line 'Set-Location 02-python' -d 30
  Start-Sleep -Seconds 3
  Send-Line 'Get-Location' -d 35
  Start-Sleep -Seconds 4
  Send-Line 'Set-Location ..' -d 35
  Start-Sleep -Seconds 4
  End-Clip $rec 'CAP-09'
}

# ================= CAP-12 =================
if (Want 'CAP-12') {
  if (-not $script:win) { $script:win = Start-FilmWindow $devPath }
  $rec = Begin-Clip 'CAP-12'
  Send-Line 'cd 01-foundations' -d 35
  Start-Sleep -Seconds 2
  Send-Line 'Format-Hex hello.py | Select-Object -First 3' -d 30
  Start-Sleep -Seconds 8
  Send-Line 'Format-Hex hello-crlf.py | Select-Object -First 3' -d 30
  Start-Sleep -Seconds 8
  End-Clip $rec 'CAP-12'
}

# ================= CAP-11 =================
if (Want 'CAP-11') {
  if (-not $script:win) { $script:win = Start-FilmWindow $devPath }
  Add-Type -AssemblyName UIAutomationClient, UIAutomationTypes
  Add-Type -TypeDefinition 'using System; using System.Runtime.InteropServices; public class W32B { [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h,int c); [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h); [DllImport("user32.dll")] public static extern bool SetCursorPos(int x,int y); [DllImport("user32.dll")] public static extern void mouse_event(uint f,uint dx,uint dy,uint d,int e); }'
  function Find-In([object]$scope, [string]$name, [int]$tries = 15) {
    for ($i = 0; $i -lt $tries; $i++) {
      $cond = New-Object System.Windows.Automation.PropertyCondition([System.Windows.Automation.AutomationElement]::NameProperty, $name)
      $el = $scope.FindFirst([System.Windows.Automation.TreeScope]::Descendants, $cond)
      if ($el) { return $el }
      Start-Sleep -Milliseconds 700
    }
    return $null
  }
  function Click-U($el) {
    $r = $el.Current.BoundingRectangle
    $x = [int]($r.X + $r.Width / 2); $y = [int]($r.Y + $r.Height / 2)
    "CLICK=" + $x + "," + $y
    [W32B]::SetCursorPos($x, $y) | Out-Null
    Start-Sleep -Milliseconds 400
    [W32B]::mouse_event(0x0002, 0, 0, 0, 0)
    Start-Sleep -Milliseconds 150
    [W32B]::mouse_event(0x0004, 0, 0, 0, 0)
    Start-Sleep -Milliseconds 900
  }
  function Get-CodeWindow([int]$tries = 25) {
    $root = [System.Windows.Automation.AutomationElement]::RootElement
    for ($i = 0; $i -lt $tries; $i++) {
      $all = $root.FindAll([System.Windows.Automation.TreeScope]::Children, [System.Windows.Automation.Condition]::TrueCondition)
      foreach ($w in $all) {
        $n = $w.Current.Name
        if ($n -and $n -match 'Visual Studio Code') { return $w }
      }
      Start-Sleep -Milliseconds 800
    }
    return $null
  }
  $rec = Begin-Clip 'CAP-11'
  Start-Sleep -Seconds 5
  Send-Line 'python hello-cp.py' -d 45
  Start-Sleep -Seconds 8
  Send-Line '[Console]::OutputEncoding' -d 35
  Start-Sleep -Seconds 4
  Send-Line '$OutputEncoding' -d 45
  Start-Sleep -Seconds 4
  Send-Line 'code hello-cp.py --disable-gpu' -d 40
  $cw = Get-CodeWindow 30
  "CODE_WIN=" + [bool]$cw
  if ($cw) {
    $h = [IntPtr]$cw.Current.NativeWindowHandle
    [W32B]::ShowWindow($h, 3) | Out-Null
    [W32B]::SetForegroundWindow($h) | Out-Null
  }
  Start-Sleep -Seconds 18
  $ws.AppActivate([int]$cw.Current.ProcessId) | Out-Null
  Start-Sleep -Seconds 4
  $codeEl = Get-CodeWindow 20
  function Wait-QuickInput([int]$sec = 12) {
    $root = [System.Windows.Automation.AutomationElement]::RootElement
    $deadline = (Get-Date).AddSeconds($sec)
    while ((Get-Date) -lt $deadline) {
      $c1 = New-Object System.Windows.Automation.PropertyCondition([System.Windows.Automation.AutomationElement]::NameProperty, 'input')
      $el = $root.FindFirst([System.Windows.Automation.TreeScope]::Descendants, $c1)
      if ($el) { return $true }
      Start-Sleep -Milliseconds 500
    }
    return $false
  }
  function Focus-Code() {
    $p = Get-Process Code -ErrorAction SilentlyContinue | Where-Object { $_.MainWindowHandle -ne [IntPtr]::Zero } | Select-Object -First 1
    if ($p) {
      [W32B]::ShowWindow($p.MainWindowHandle, 3) | Out-Null
      [W32B]::SetForegroundWindow($p.MainWindowHandle) | Out-Null
      Start-Sleep -Milliseconds 800
      Write-Host ("FG_MATCH=" + ([W32B]::GetForegroundWindow() -eq $p.MainWindowHandle))
    } else { Write-Host "FG_NO_CODE" }
  }
  function Shot([string]$n) {
    Add-Type -AssemblyName System.Drawing -ErrorAction SilentlyContinue
    Add-Type -AssemblyName System.Windows.Forms -ErrorAction SilentlyContinue
    $b = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds
    $bmp = New-Object System.Drawing.Bitmap $b.Width, $b.Height
    $g = [System.Drawing.Graphics]::FromImage($bmp)
    $g.CopyFromScreen($b.Location, [System.Drawing.Point]::Empty, $b.Size)
    $g.Dispose()
    $bmp.Save((Join-Path $outDir ("CAP-11-step" + $n + ".png")), [System.Drawing.Imaging.ImageFormat]::Png)
    $bmp.Dispose()
  }
  function Set-QuickInput([string]$text) {
    $root = [System.Windows.Automation.AutomationElement]::RootElement
    $condEdit = New-Object System.Windows.Automation.PropertyCondition([System.Windows.Automation.AutomationElement]::ControlTypeProperty, [System.Windows.Automation.ControlType]::Edit)
    for ($i = 0; $i -lt 24; $i++) {
      $edits = $root.FindAll([System.Windows.Automation.TreeScope]::Descendants, $condEdit)
      foreach ($e in $edits) {
        $r = $e.Current.BoundingRectangle
        if ($r.Width -lt 150 -or $r.Y -gt 260) { continue }
        $vp = $null
        if ($e.TryGetCurrentPattern([System.Windows.Automation.ValuePattern]::Pattern, [ref]$vp)) {
          try { $vp.SetValue($text); Write-Host ("QI_SET=" + $text); return $true } catch {}
        }
      }
      Start-Sleep -Milliseconds 500
    }
    Write-Host ("QI_SET_FAIL=" + $text)
    return $false
  }
  function Find-ByName([string]$name, [int]$minY = -1) {
    $root = [System.Windows.Automation.AutomationElement]::RootElement
    $cond = New-Object System.Windows.Automation.PropertyCondition([System.Windows.Automation.AutomationElement]::NameProperty, $name)
    $all = $root.FindAll([System.Windows.Automation.TreeScope]::Descendants, $cond)
    foreach ($e in $all) {
      $r = $e.Current.BoundingRectangle
      if ($r.Height -gt 0 -and $r.Width -gt 0 -and $r.Y -ge $minY) { return $e }
    }
    return $null
  }
  function Click-El($el) {
    $r = $el.Current.BoundingRectangle
    $x = [int]($r.X + $r.Width / 2); $y = [int]($r.Y + $r.Height / 2)
    Write-Host ("CLICK_AT=" + $x + "," + $y)
    [W32B]::SetCursorPos($x, $y) | Out-Null
    Start-Sleep -Milliseconds 400
    [W32B]::mouse_event(0x0002, 0, 0, 0, 0)
    Start-Sleep -Milliseconds 150
    [W32B]::mouse_event(0x0004, 0, 0, 0, 0)
    Start-Sleep -Milliseconds 1200
  }
  function Click-At([int]$x, [int]$y) {
    Write-Host ("CLICK_AT=" + $x + "," + $y)
    [W32B]::SetCursorPos($x, $y) | Out-Null
    Start-Sleep -Milliseconds 500
    [W32B]::mouse_event(0x0002,0,0,0,0); Start-Sleep -Milliseconds 150; [W32B]::mouse_event(0x0004,0,0,0,0)
    Start-Sleep -Milliseconds 1200
  }
  Focus-Code
  Start-Sleep -Seconds 1
  Shot 'a'
  Click-At 1697 1019
  Start-Sleep -Seconds 2
  Shot 'b'
  Click-At 960 46
  Start-Sleep -Seconds 3
  Shot 'c'
  Focus-Code
  Send-Text '1256' -d 90
  Start-Sleep -Seconds 2
  Shot 'd'
  Focus-Code
  $ws.SendKeys('{ENTER}')
  Start-Sleep -Seconds 6
  Shot 'e'
  Click-At 1697 1019
  Start-Sleep -Seconds 2
  Shot 'f'
  Focus-Code
  $ws.SendKeys('{DOWN}')
  Start-Sleep -Seconds 1
  Focus-Code
  $ws.SendKeys('{ENTER}')
  Start-Sleep -Seconds 3
  Shot 'g'
  Focus-Code
  $ws.SendKeys('^a')
  Start-Sleep -Milliseconds 400
  Send-Text 'UTF-8' -d 90
  Start-Sleep -Seconds 2
  Shot 'h'
  Focus-Code
  $ws.SendKeys('{ENTER}')
  Start-Sleep -Seconds 6
  Shot 'i'
  if ($cw) { $ws.AppActivate([int]$cw.Current.ProcessId) | Out-Null; Start-Sleep -Seconds 2; $ws.SendKeys('%{F4}'); Start-Sleep -Seconds 6 }
  $ch = (Get-Process -Id $script:win.Id -ErrorAction SilentlyContinue).MainWindowHandle
  Write-Host ("CONSOLE_HANDLE=" + $ch)
  if ($ch -and $ch -ne [IntPtr]::Zero) {
    [W32B]::ShowWindow($ch, 3) | Out-Null
    [W32B]::SetForegroundWindow($ch) | Out-Null
    Start-Sleep -Seconds 2
    Click-At 600 600
    Start-Sleep -Seconds 2
  }
  Shot 'j'
  $ws.AppActivate($script:win.Id) | Out-Null
  Start-Sleep -Seconds 2
  Send-Line 'cls' -d 40
  Start-Sleep -Seconds 2
  Shot 'k'
  Send-Line 'python hello-cp.py' -d 45
  Start-Sleep -Seconds 9
  Shot 'l'
  End-Clip $rec 'CAP-11'
}

# ================= CAP-05 =================
if (Want 'CAP-05') {
  Add-Type -AssemblyName UIAutomationClient, UIAutomationTypes
  Add-Type -TypeDefinition 'using System; using System.Runtime.InteropServices; public class W32 { [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h,int c); [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h); [DllImport("user32.dll")] public static extern bool SetCursorPos(int x,int y); [DllImport("user32.dll")] public static extern void mouse_event(uint f,uint dx,uint dy,uint d,int e); }'
  function Find-ByName([string]$name, [int]$tries = 20) {
    $root = [System.Windows.Automation.AutomationElement]::RootElement
    for ($i = 0; $i -lt $tries; $i++) {
      $cond = New-Object System.Windows.Automation.PropertyCondition([System.Windows.Automation.AutomationElement]::NameProperty, $name)
      $el = $root.FindFirst([System.Windows.Automation.TreeScope]::Descendants, $cond)
      if ($el) { return $el }
      Start-Sleep -Milliseconds 700
    }
    return $null
  }
  function Click-El($el) {
    $r = $el.Current.BoundingRectangle
    $x = [int]($r.X + $r.Width / 2); $y = [int]($r.Y + $r.Height / 2)
    "CLICK=" + $x + "," + $y
    [W32]::SetCursorPos($x, $y) | Out-Null
    Start-Sleep -Milliseconds 500
    [W32]::mouse_event(0x0002, 0, 0, 0, 0)
    Start-Sleep -Milliseconds 150
    [W32]::mouse_event(0x0004, 0, 0, 0, 0)
  }
  foreach ($d in @('00-notes','01-foundations','02-python','03-sql','04-projects','99-scratch')) { New-Item -ItemType Directory -Force (Join-Path $proj $d) | Out-Null }
  if (-not (Test-Path (Join-Path $found 'hello.py'))) { Set-Content -Path (Join-Path $found 'hello.py') -Value 'print("hello from a python file")' -Encoding utf8 }
  if (-not (Test-Path (Join-Path $proj 'README.md'))) { Set-Content -Path (Join-Path $proj 'README.md') -Value 'course notes' -Encoding utf8 }
  $txtFile = Join-Path $proj 'notes.txt'
  if (-not (Test-Path $txtFile)) { Set-Content -Path $txtFile -Value 'notes' -Encoding utf8 }
  "TXT_FILE=" + (Test-Path $txtFile)
  "TREE=" + ((Get-ChildItem $proj -Force | ForEach-Object { $_.Name }) -join ',')
  $hidFile = Join-Path $proj 'notes-hidden.txt'
  if (-not (Test-Path $hidFile)) { Set-Content -Path $hidFile -Value 'hidden notes' -Encoding utf8; (Get-Item $hidFile -Force).Attributes = 'Hidden' }
  "HIDDEN_FILE=" + (Test-Path $hidFile) + " ATTR=" + ((Get-Item $hidFile -Force).Attributes)
  $advKey = 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Explorer\Advanced'
  New-ItemProperty -Path $advKey -Name HideFileExt -PropertyType DWord -Value 1 -Force | Out-Null
  "EXT_BEFORE=" + (Get-ItemProperty $advKey).HideFileExt
  if ($script:win) { try { Stop-Process -Id $script:win.Id -Force } catch {}; Start-Sleep -Seconds 2; $script:win = $null }
  Start-Process explorer.exe -ArgumentList $proj
  Start-Sleep -Seconds 7
  $win = Find-ByName 'data-engineering-course' 20
  "WIN_FOUND=" + [bool]$win
  if ($win) {
    $walker = [System.Windows.Automation.TreeWalker]::ControlViewWalker
    $top = $win
    $guard = 0
    while ($top -and $top.Current.ControlType.ProgrammaticName -ne 'ControlType.Window' -and $guard -lt 12) { $top = $walker.GetParent($top); $guard++ }
    "TOP_LEVEL=" + [bool]$top + " NAME=" + $(if ($top) { $top.Current.Name } else { '' })
    $h = [IntPtr]$top.Current.NativeWindowHandle
    "TOPHANDLE=" + $h
    Place-Window $h 0 0 1920 1080
    $tbOnly = [Stg]::FindWindow('Shell_TrayWnd', $null)
    if ($tbOnly -ne [IntPtr]::Zero) { [void][Stg]::ShowWindow($tbOnly, 0); "TBAR_HIDDEN=1" }
    [void][Stg]::ShowWindow($h, 5)
    [void][Stg]::SetWindowPos($h, [IntPtr](-1), 0, 0, 1920, 1080, 0x0040)
    [W32]::SetForegroundWindow($h) | Out-Null
    Hide-Stage -keep $h
    [W32]::SetForegroundWindow($h) | Out-Null
    Start-Sleep -Seconds 3
  }
  $ws.AppActivate('data-engineering-course') | Out-Null
  Start-Sleep -Seconds 3
  $script:recTarget = 'desktop'
  $script:keepHwnd = $h
  $rec = Begin-Clip 'CAP-05' -NoWindow
  function Open-ViewMenu {
    $cond = New-Object System.Windows.Automation.AndCondition(
      (New-Object System.Windows.Automation.PropertyCondition([System.Windows.Automation.AutomationElement]::NameProperty, 'View')),
      (New-Object System.Windows.Automation.PropertyCondition([System.Windows.Automation.AutomationElement]::ControlTypeProperty, [System.Windows.Automation.ControlType]::Button)))
    $root = [System.Windows.Automation.AutomationElement]::RootElement
    $btn = $root.FindFirst([System.Windows.Automation.TreeScope]::Descendants, $cond)
    "VIEWBTN=" + [bool]$btn
    if ($btn) {
      try { $btn.GetCurrentPattern([System.Windows.Automation.InvokePattern]::Pattern).Invoke(); "VIEWINVOKE=1" } catch { "VIEWINVOKE_FAIL=" + $_.Exception.Message }
    } else { $ws.SendKeys('%v') }
    Start-Sleep -Seconds 3
  }
  function Open-ShowSubmenu {
    $root2 = [System.Windows.Automation.AutomationElement]::RootElement
    $cond2 = New-Object System.Windows.Automation.PropertyCondition([System.Windows.Automation.AutomationElement]::NameProperty, 'Show')
    $el = $root2.FindFirst([System.Windows.Automation.TreeScope]::Descendants, $cond2)
    "SHOWBTN=" + [bool]$el
    if ($el) {
      try { $el.GetCurrentPattern([System.Windows.Automation.ExpandCollapsePattern]::Pattern).Expand(); "SHOWEXPAND=1" }
      catch { try { $el.GetCurrentPattern([System.Windows.Automation.InvokePattern]::Pattern).Invoke(); "SHOWINVOKE=1" } catch { "SHOW_FAIL=" + $_.Exception.Message } }
    }
    Start-Sleep -Seconds 3
  }
  Open-ViewMenu
  Open-ShowSubmenu
  $e1 = Find-ByName 'File name extensions' 12
  "FOUND_EXT=" + [bool]$e1
  if ($e1) { Click-El $e1 }
  Start-Sleep -Seconds 6
  Open-ViewMenu
  Open-ShowSubmenu
  $e2 = Find-ByName 'Hidden items' 15
  "FOUND_HIDDEN=" + [bool]$e2
  if ($e2) { "HIDDEN_OFFSCREEN=" + $e2.Current.IsOffscreen; "HIDDEN_ENABLED=" + $e2.Current.IsEnabled; Click-El $e2 }
  Start-Sleep -Seconds 6
  $advMid = Get-ItemProperty 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Explorer\Advanced'
  "TOGGLES_MID=" + $advMid.HideFileExt + "/" + $advMid.Hidden
  if ($advMid.Hidden -ne 1) {
    Open-ViewMenu
    Open-ShowSubmenu
    $e3 = Find-ByName 'Hidden items' 15
    "RETRY_HIDDEN=" + [bool]$e3
    if ($e3) { Click-El $e3 }
    Start-Sleep -Seconds 6
  }
  $ws.SendKeys('%v')
  Start-Sleep -Seconds 4
  $adv2 = Get-ItemProperty 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Explorer\Advanced'
  "TOGGLES=" + $adv2.HideFileExt + "/" + $adv2.Hidden
  Start-Sleep -Seconds 6
  End-Clip $rec 'CAP-05'
  Get-Process explorer -ErrorAction SilentlyContinue | Where-Object { $_.MainWindowTitle -like '*data-engineering*' } | ForEach-Object { try { $_.CloseMainWindow() | Out-Null } catch {} }
}

Get-ChildItem $outDir | ForEach-Object { "ARTIFACT=" + $_.Name + " " + $_.Length }
if ($script:win) { Stop-Process -Id $script:win.Id -Force -ErrorAction SilentlyContinue }
Stop-Transcript | Out-Null
