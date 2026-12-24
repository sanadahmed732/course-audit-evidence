param(
  [string]$Clips = 'L4-S1',
  [string]$OutDir = 'out',
  [int]$FontPx = 26,
  [string]$Face = 'Consolas'
)
# Lecture 4 capture. One Git Bash window (A) full width, VS Code on demand, one
# uninterrupted take, beats driven from out/BEATSET.json. Each beat carries the
# cue's real duration in `seconds`; a `pad` step sleeps until beat start +
# seconds + 2.0, so a page's footage cannot come out short because a command
# ran faster than estimated.
$ErrorActionPreference = 'Stop'
New-Item -ItemType Directory -Force $OutDir | Out-Null
$script:runLog = Join-Path $OutDir ("run-" + $env:GITHUB_RUN_ID + ".log")
try { Start-Transcript -Path $script:runLog -Force | Out-Null } catch { }
$script:logFile = Join-Path $OutDir ("capture-" + $env:GITHUB_RUN_ID + ".log")
if (Test-Path $script:logFile) { Remove-Item $script:logFile -Force }
function Log([string]$m) {
  $line = (Get-Date).ToString('HH:mm:ss') + ' ' + $m
  Write-Host $line
  Add-Content -LiteralPath $script:logFile -Value $line -Encoding UTF8
}

# ---------------- ffmpeg ----------------
$ffmpeg = $null
$c = Get-Command ffmpeg -ErrorAction SilentlyContinue
if ($c) { $ffmpeg = $c.Source }
if (-not $ffmpeg) { $ffmpeg = Get-ChildItem 'C:\ProgramData\chocolatey\lib' -Filter ffmpeg.exe -Recurse -ErrorAction SilentlyContinue | Select-Object -First 1 -ExpandProperty FullName }
if (-not $ffmpeg) { throw 'FFMPEG_MISSING' }
Log ("FFMPEG=" + $ffmpeg)

# ---------------- display: force 1920x1080, then assert it ----------------
$dispSrc = @'
using System;
using System.Runtime.InteropServices;
public class Disp {
  [StructLayout(LayoutKind.Sequential, CharSet = CharSet.Ansi)]
  public struct DEVMODE {
    [MarshalAs(UnmanagedType.ByValTStr, SizeConst = 32)] public string dmDeviceName;
    public short dmSpecVersion; public short dmDriverVersion; public short dmSize; public short dmDriverExtra;
    public int dmFields; public int dmPositionX; public int dmPositionY; public int dmDisplayOrientation;
    public int dmDisplayFixedOutput; public short dmColor; public short dmDuplex; public short dmYResolution;
    public short dmTTOption; public short dmCollate;
    [MarshalAs(UnmanagedType.ByValTStr, SizeConst = 32)] public string dmFormName;
    public short dmLogPixels; public int dmBitsPerPel; public int dmPelsWidth; public int dmPelsHeight;
    public int dmDisplayFlags; public int dmDisplayFrequency;
    public int dmICMMethod; public int dmICMIntent; public int dmMediaType; public int dmDitherType;
    public int dmReserved1; public int dmReserved2; public int dmPanningWidth; public int dmPanningHeight;
  }
  [DllImport("user32.dll", CharSet = CharSet.Ansi)] public static extern bool EnumDisplaySettings(string dev, int mode, ref DEVMODE dm);
  [DllImport("user32.dll", CharSet = CharSet.Ansi)] public static extern int ChangeDisplaySettings(ref DEVMODE dm, int flags);
  public static int SetMode(int w, int h) {
    DEVMODE dm = new DEVMODE(); dm.dmSize = (short)Marshal.SizeOf(typeof(DEVMODE));
    if (!EnumDisplaySettings(null, -1, ref dm)) return -1;
    dm.dmPelsWidth = w; dm.dmPelsHeight = h;
    dm.dmFields = 0x80000 | 0x100000;
    return ChangeDisplaySettings(ref dm, 0);
  }
}
'@
$dispFile = Join-Path $env:RUNNER_TEMP 'disp.cs'
[System.IO.File]::WriteAllText($dispFile, $dispSrc, (New-Object System.Text.UTF8Encoding($false)))
Add-Type -Path $dispFile
$rcDisp = [Disp]::SetMode(1920, 1080)
Add-Type -AssemblyName System.Windows.Forms
Start-Sleep -Milliseconds 800
$scr = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds
Log ("DISP_RC=" + $rcDisp + " SCREEN=" + $scr.Width + "x" + $scr.Height)
if ($scr.Width -ne 1920 -or $scr.Height -ne 1080) { throw ("SCREEN_NOT_1080P: " + $scr.Width + "x" + $scr.Height) }

# ---------------- pinned python 3.14.11 ----------------
$target = Join-Path $env:LOCALAPPDATA 'Programs\Python\Python31411-Capture'
$pyExe = Join-Path $target 'python.exe'
if (-not (Test-Path -LiteralPath $pyExe)) {
  $installer = Join-Path $env:TEMP 'python-3.14.11-amd64.exe'
  Invoke-WebRequest -UseBasicParsing -ErrorAction Stop -Uri 'https://www.python.org/ftp/python/3.14.11/python-3.14.11-amd64.exe' -OutFile $installer
  $expected = '6151191bc5710e215e92edd214056313415330105e563c8028b78054539dabae'
  if ((Get-FileHash -LiteralPath $installer -Algorithm SHA256).Hash -ne $expected) { throw 'PIN_INSTALLER_INTEGRITY_FAILED' }
  $argsForInstaller = '/quiet InstallAllUsers=0 PrependPath=0 Include_launcher=0 Include_test=0 TargetDir="' + $target + '"'
  $installed = Start-Process $installer -ArgumentList $argsForInstaller -Wait -PassThru -ErrorAction Stop
  if ($installed.ExitCode -ne 0) { throw ("PIN_INSTALL_FAILED: exit=" + $installed.ExitCode) }
}
if (-not (Test-Path -LiteralPath $pyExe)) { throw 'PIN_INSTALL_FAILED: python.exe missing' }
$ver = (& $pyExe --version | Out-String).Trim()
if ($ver -ne 'Python 3.14.11') { throw ("PIN_VERSION_MISMATCH: " + $ver) }
Log ("PIN=" + $ver)

# ---------------- beatset ----------------
if (-not (Test-Path 'out/BEATSET.json')) { throw 'BEATSET_MISSING' }
$bs = Get-Content 'out/BEATSET.json' -Raw | ConvertFrom-Json
$startDir = '/c/course'
if ($bs.cwd) { $startDir = [string]$bs.cwd }
$beats = @()
foreach ($b in $bs.beats) { $beats += $b }
$prep = @()
if ($bs.prep) { foreach ($p in $bs.prep) { $prep += [string]$p } }
Log ('BEATSET=' + $bs.session + ' BEATS=' + $beats.Count + ' PREP=' + $prep.Count)

# ---------------- stage C:\course\04 ----------------
$proj = 'C:\course'
$u = New-Object System.Text.UTF8Encoding($false)
foreach ($d in @('04','01\data','01\scripts','01\logs')) { New-Item -ItemType Directory -Force (Join-Path $proj $d) | Out-Null }
$assetFiles = @('start_project.py','check_repo.py')
$assetDir = Join-Path (Get-Location) 'assets/l4'
if (Test-Path $assetDir) { $assetFiles = @(Get-ChildItem $assetDir -File | Select-Object -ExpandProperty Name) }
foreach ($f in $assetFiles) {
  $src = Join-Path (Get-Location) ('assets/l4/' + $f)
  if (-not (Test-Path $src)) { throw ('ASSET_MISSING: ' + $src) }
  Copy-Item $src (Join-Path $proj ('04\' + $f)) -Force
  $dl = Join-Path $HOME 'Downloads'
  New-Item -ItemType Directory -Force $dl | Out-Null
  Copy-Item $src (Join-Path $dl $f) -Force
}
Log 'STAGE=C:\course\04 with start_project.py and check_repo.py (and in ~/Downloads)'

# ---------------- VS Code ----------------
$vsc = 'C:\vscode'
$codeExe = Join-Path $vsc 'Code.exe'
if (-not (Test-Path $codeExe)) {
  try {
    $zip = Join-Path $env:TEMP 'vscode.zip'
    Invoke-WebRequest -Uri 'https://update.code.visualstudio.com/latest/win32-x64-archive/stable' -OutFile $zip -UseBasicParsing
    Expand-Archive -Path $zip -DestinationPath $vsc -Force
    Log 'VSCODE=unpacked'
  } catch { Log ('VSCODE=fail ' + $_.Exception.Message) }
} else { Log 'VSCODE=already unpacked' }
if (-not (Test-Path $codeExe)) { throw 'VSCODE_MISSING' }
$udd = 'C:\course\vscode-profile'
New-Item -ItemType Directory -Force (Join-Path $udd 'User') | Out-Null
$settings = '{"files.eol":"\r\n","editor.autoIndent":"none","editor.tabSize":2,"editor.insertSpaces":true,"editor.fontSize":26,"editor.fontFamily":"Consolas","editor.lineHeight":38,"workbench.startupEditor":"none","window.zoomLevel":0,"git.enabled":false,"telemetry.telemetryLevel":"off","editor.minimap.enabled":false,"editor.renderWhitespace":"none","workbench.tips.enabled":false,"security.workspace.trust.enabled":false,"editor.quickSuggestions":false,"editor.acceptSuggestionOnEnter":"off","editor.inlineSuggest.enabled":false,"editor.wordBasedSuggestions":"off","editor.suggestOnTriggerCharacters":false,"editor.parameterHints.enabled":false,"chat.disableAIFeatures":true,"chat.commandCenter.enabled":false,"workbench.secondarySideBar.defaultVisibility":"hidden","workbench.activityBar.location":"top","workbench.editor.showTabs":"single","window.commandCenter":false,"workbench.layoutControl.enabled":false,"breadcrumbs.enabled":true,"window.titleBarStyle":"custom","workbench.editor.enablePreview":false}'
[System.IO.File]::WriteAllText((Join-Path $udd 'User\settings.json'), $settings, $u)
Log ('GUIPROFILE=' + $udd)

# a `code` shim, so the page can type `code .` and still get our isolated profile
$shimDir = Join-Path $proj 'bin'
New-Item -ItemType Directory -Force $shimDir | Out-Null
$shim = "#!/bin/sh`nexec /c/vscode/bin/code --disable-extensions --disable-workspace-trust --user-data-dir `"C:/course/vscode-profile`" `"`$@`"`n"
[System.IO.File]::WriteAllText((Join-Path $shimDir 'code'), $shim, $u)
$gbx = 'C:\Program Files\Git\bin\bash.exe'
& $gbx -lc 'chmod +x /c/course/bin/code'
$shimVer = (& $gbx -c '/c/course/bin/code --version 2>&1 | head -1') 2>&1
Log ('CODESHIM=' + (Join-Path $shimDir 'code') + ' VERSION=' + ($shimVer | Out-String).Trim())

# the default VS Code profile too, so any launch that misses the shim still behaves
$defProfile = Join-Path $env:APPDATA 'Code\User'
New-Item -ItemType Directory -Force $defProfile | Out-Null
[System.IO.File]::WriteAllText((Join-Path $defProfile 'settings.json'), $settings, $u)
Log ('DEFPROFILE=' + $defProfile)

# ---------------- mintty ----------------
$mintty = 'C:\Program Files\Git\usr\bin\mintty.exe'
if (-not (Test-Path $mintty)) { throw 'MINTTY_MISSING' }
$minttyrc = Join-Path $HOME '.minttyrc'
$rcText = @"
Font=$Face
FontHeight=$FontPx
FontSmoothing=default
Scrollbar=none
CursorType=block
BoldAsFont=no
Locale=C
Term=xterm-256color
"@
[System.IO.File]::WriteAllText($minttyrc, $rcText, $u)
$runnerCmd = Join-Path $env:TEMP 'course-run.cmd'
[System.IO.File]::WriteAllText($runnerCmd, '"C:\Program Files\Git\bin\bash.exe" --rcfile /c/course/.rc -i' + "`r`n", $u)
$rc = "PS1='\[\e[1;32m\]\w\[\e[0m\] \$ '`nexport PATH=/c/course/bin:/c/vscode/bin:`$PATH`ncd $startDir`n"
[System.IO.File]::WriteAllText((Join-Path $proj '.rc'), $rc, $u)
Log ('RC=' + ($rc -replace "`n", ' | '))

Add-Type -TypeDefinition @'
using System;
using System.Text;
using System.Collections.Generic;
using System.Runtime.InteropServices;
public class Win {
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
  [DllImport("kernel32.dll")] public static extern uint GetCurrentThreadId();
  [DllImport("user32.dll")] public static extern bool AttachThreadInput(uint a, uint b, bool attach);
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECT r);
  [DllImport("user32.dll")] public static extern bool GetClientRect(IntPtr h, out RECT r);
  [DllImport("user32.dll")] public static extern bool ClientToScreen(IntPtr h, ref POINT p);
  [StructLayout(LayoutKind.Sequential)] public struct RECT { public int Left, Top, Right, Bottom; }
  [StructLayout(LayoutKind.Sequential)] public struct POINT { public int X, Y; }
  public static bool ForceForeground(IntPtr h) {
    uint pid; uint fg = GetWindowThreadProcessId(GetForegroundWindow(), out pid);
    uint me = GetCurrentThreadId();
    bool ok = false;
    if (fg != me) { AttachThreadInput(me, fg, true); }
    ShowWindow(h, 9);
    ok = SetForegroundWindow(h);
    if (fg != me) { AttachThreadInput(me, fg, false); }
    return ok;
  }
  public static string TitleOf(IntPtr h) { StringBuilder t = new StringBuilder(256); GetWindowText(h, t, 256); return t.ToString(); }
  public static IntPtr ByClassAndTitle(string cls, string title) {
    IntPtr found = IntPtr.Zero;
    EnumWindows(delegate(IntPtr h, IntPtr l) {
      if (!IsWindowVisible(h)) return true;
      StringBuilder c = new StringBuilder(256); GetClassName(h, c, 256);
      if (c.ToString() != cls) return true;
      StringBuilder t = new StringBuilder(256); GetWindowText(h, t, 256);
      if (t.ToString().IndexOf(title, StringComparison.OrdinalIgnoreCase) < 0) return true;
      found = h; return false;
    }, IntPtr.Zero);
    return found;
  }
  public static void Click(int x, int y) {
    SetCursorPos(x, y);
    mouse_event(0x0002, 0, 0, 0, UIntPtr.Zero);
    mouse_event(0x0004, 0, 0, 0, UIntPtr.Zero);
  }
  [DllImport("user32.dll")] static extern bool SetCursorPos(int x, int y);
  [DllImport("user32.dll")] static extern void mouse_event(uint f, uint dx, uint dy, uint d, UIntPtr e);
}
'@

Add-Type -TypeDefinition @'
using System;
using System.ComponentModel;
using System.Runtime.InteropServices;
using System.Threading;
public class Keys {
  [StructLayout(LayoutKind.Sequential)] public struct KEYBDINPUT { public ushort Vk, Scan; public uint Flags, Time; public UIntPtr ExtraInfo; }
  [StructLayout(LayoutKind.Explicit, Size=40)] public struct INPUT { [FieldOffset(0)] public uint Type; [FieldOffset(8)] public KEYBDINPUT Key; }
  [DllImport("user32.dll", SetLastError=true)] static extern uint SendInput(uint n, INPUT[] r, int cb);
  [DllImport("user32.dll")] static extern IntPtr GetForegroundWindow();
  [DllImport("user32.dll")] static extern uint GetWindowThreadProcessId(IntPtr h, out uint pid);
  [DllImport("user32.dll", CharSet=CharSet.Unicode)] static extern bool PostMessageW(IntPtr h, uint msg, IntPtr w, IntPtr l);
  public static void PostChar(IntPtr h, char c) { PostMessageW(h, 0x0102, (IntPtr)c, (IntPtr)1); }
  public static void PostText(IntPtr h, string text, int delay) {
    foreach (char c in text) { PostMessageW(h, 0x0102, (IntPtr)c, (IntPtr)1); Thread.Sleep(delay); }
    Thread.Sleep(150);
    PostMessageW(h, 0x0100, (IntPtr)13, (IntPtr)0);
    PostMessageW(h, 0x0102, (IntPtr)13, (IntPtr)1);
    PostMessageW(h, 0x0101, (IntPtr)13, (IntPtr)0);
  }
  public static void CtrlC(IntPtr target) {
    IntPtr fg = GetForegroundWindow();
    uint a1, a2;
    GetWindowThreadProcessId(target, out a1);
    GetWindowThreadProcessId(fg, out a2);
    if (fg != target && a1 != a2) { throw new InvalidOperationException("window lost focus"); }
    INPUT[] a = new INPUT[4];
    for (int i = 0; i < 4; i++) { a[i].Type = 1; }
    a[0].Key.Vk = 0x11; a[0].Key.Scan = 0x1D;
    a[1].Key.Vk = 0x43; a[1].Key.Scan = 0x2E;
    a[2].Key.Vk = 0x43; a[2].Key.Scan = 0x2E; a[2].Key.Flags = 2;
    a[3].Key.Vk = 0x11; a[3].Key.Scan = 0x1D; a[3].Key.Flags = 2;
    if (SendInput(4, a, Marshal.SizeOf(typeof(INPUT))) != 4) { throw new Win32Exception(Marshal.GetLastWin32Error()); }
  }
  public static void PostKey(IntPtr h, int vk, int scan, bool extended) {
    long lp = 1 | ((long)scan << 16) | (extended ? (1L << 24) : 0L);
    PostMessageW(h, 0x0100, (IntPtr)vk, (IntPtr)lp);
    Thread.Sleep(60);
    PostMessageW(h, 0x0101, (IntPtr)vk, (IntPtr)(lp | (1L << 30) | (1L << 31)));
  }
}
'@

$env:PATH = "$target;" + $env:PATH
$env:TERM = 'xterm-256color'

# ---------------- prep, off camera ----------------
if ($prep.Count -gt 0) {
  $prepCmd = "cd $startDir ; " + ($prep -join ' ; ')
  $prepOut = & 'C:\Program Files\Git\bin\bash.exe' -c $prepCmd 2>&1
  foreach ($pl in $prepOut) { Log ('PREP_OUT=' + $pl) }
  Log ('PREP=' + $prepCmd)
}

# ---------------- window A ----------------
$pA = Start-Process $mintty -ArgumentList @('--title','L4-A','--size','142,29','-e',$runnerCmd) -PassThru -ErrorAction Stop
Log ('MINTTY_A_PID=' + $pA.Id)
$hA = [IntPtr]::Zero
for ($i = 0; $i -lt 40; $i++) { $hA = [Win]::ByClassAndTitle('mintty','L4-A'); if ($hA -ne [IntPtr]::Zero) { break }; Start-Sleep -Milliseconds 300 }
if ($hA -eq [IntPtr]::Zero) { throw 'WINDOW_A_NOT_FOUND' }
[void][Win]::ShowWindow($hA, 3)
Start-Sleep -Milliseconds 800
[void][Win]::SetWindowPos($hA, [IntPtr]::Zero, 0, 0, 1920, 1040, 0x40)
Start-Sleep -Milliseconds 600
$cr = New-Object 'Win+RECT'
[void][Win]::GetClientRect($hA, [ref]$cr)
$cwA = $cr.Right - $cr.Left; $chA = $cr.Bottom - $cr.Top
$pt = New-Object 'Win+POINT'
[void][Win]::ClientToScreen($hA, [ref]$pt)
$script:hA = $hA
Log ("A_CLIENT=" + $cwA + "x" + $chA + " ORIGIN=" + $pt.X + "," + $pt.Y + " CELL=" + [math]::Round($cwA/142.0,2) + "x" + [math]::Round($chA/29.0,2) + " TITLE=" + [Win]::TitleOf($hA))
[Keys]::PostText($hA, 'clear', 30)
Start-Sleep -Milliseconds 600

# ---------------- warm VS Code off camera (page 08 opens it with `code .`) ----------------
$warmPath = 'C:\course\04'
if (Test-Path 'C:\course\04\orders-report') { $warmPath = 'C:\course\04\orders-report' }
Log ('WARM_PATH=' + $warmPath)
$warm = Start-Process -FilePath $codeExe -ArgumentList @('--disable-extensions','--disable-workspace-trust','--user-data-dir',$udd,$warmPath) -PassThru -ErrorAction SilentlyContinue
for ($i = 0; $i -lt 40; $i++) { if ([Win]::ByClassAndTitle('Chrome_WidgetWin_1','Visual Studio Code') -ne [IntPtr]::Zero) { break }; Start-Sleep -Milliseconds 500 }
Log ('WARM_CODE=hwnd ' + [Win]::ByClassAndTitle('Chrome_WidgetWin_1','Visual Studio Code'))
# force the editor fullscreen before recording, so no title bar or desktop reaches a frame
$wh = [Win]::ByClassAndTitle('Chrome_WidgetWin_1','Visual Studio Code')
if ($wh -ne [IntPtr]::Zero) {
  [void][Win]::ShowWindow($wh, 3)
  Start-Sleep -Milliseconds 800
  for ($sz = 0; $sz -lt 3; $sz++) { [void][Win]::SetWindowPos($wh, [IntPtr]::Zero, 0, 0, 1920, 1040, 0x40); Start-Sleep -Milliseconds 600 }
  [void][Win]::ForceForeground($wh)
  Start-Sleep -Milliseconds 500
  [System.Windows.Forms.SendKeys]::SendWait('{F11}')
  Start-Sleep -Milliseconds 1500
  $rrw = New-Object 'Win+RECT'
  [void][Win]::GetWindowRect($wh, [ref]$rrw)
  $full = 0
  if ((($rrw.Right - $rrw.Left) -ge 1900) -and (($rrw.Bottom - $rrw.Top) -ge 1000)) { $full = 1 }
  Log ('CODEWINDOW=' + $rrw.Left + ',' + $rrw.Top + ',' + $rrw.Right + ',' + $rrw.Bottom + ' FULL=' + $full)
  [System.Windows.Forms.SendKeys]::SendWait('{ESC}')
  Start-Sleep -Milliseconds 400
  [System.Windows.Forms.SendKeys]::SendWait('{ESC}')
  Start-Sleep -Milliseconds 600
}

# ---------------- record ----------------
$mkv = Join-Path $OutDir 'L4-raw.mkv'
if (Test-Path $mkv) { Remove-Item $mkv -Force }
$psi = New-Object System.Diagnostics.ProcessStartInfo
$psi.FileName = $ffmpeg
$psi.Arguments = "-hide_banner -y -f gdigrab -framerate 15 -i desktop -fps_mode cfr -r 30 -pix_fmt yuv420p -c:v libx264 -preset veryfast -crf 22 `"$mkv`""
$psi.UseShellExecute = $false
$psi.RedirectStandardInput = $true
$script:recStart = Get-Date
$rec = [System.Diagnostics.Process]::Start($psi)
Start-Sleep -Seconds 3
if ($rec.HasExited) { throw ("RECORDER_EARLY_EXIT: " + $rec.ExitCode) }
Log 'REC=started'
Start-Sleep -Milliseconds 800

function Now { return [math]::Round(((Get-Date) - $script:recStart).TotalSeconds, 3) }
function Raise([string]$n) {
  if ($n -eq 'CODE') { if ($script:codeHwnd -and $script:codeHwnd -ne [IntPtr]::Zero) { if ([Win]::GetForegroundWindow() -ne $script:codeHwnd) { [void][Win]::ForceForeground($script:codeHwnd); Start-Sleep -Milliseconds 400 }; return $script:codeHwnd }; return [IntPtr]::Zero }
  if ($script:hA -and $script:hA -ne [IntPtr]::Zero) { if ([Win]::GetForegroundWindow() -ne $script:hA) { [void][Win]::ForceForeground($script:hA); Start-Sleep -Milliseconds 400 } }
  return $script:hA
}
$script:codeHwnd = [IntPtr]::Zero
function Esc([string]$t) {
  $sb = New-Object System.Text.StringBuilder
  foreach ($ch in $t.ToCharArray()) {
    $s = [string]$ch
    if ('+^%~(){}'.Contains($s)) { [void]$sb.Append('{' + $s + '}') } else { [void]$sb.Append($s) }
  }
  return $sb.ToString()
}
function TypeInCode([string]$t) {
  $lines = $t -split "`n"
  for ($i = 0; $i -lt $lines.Count; $i++) {
    if ($i -gt 0) { [System.Windows.Forms.SendKeys]::SendWait('{ENTER}'); Start-Sleep -Milliseconds 250 }
    $seg = Esc $lines[$i]
    if ($seg.Length -gt 0) { [System.Windows.Forms.SendKeys]::SendWait($seg) }
    Start-Sleep -Milliseconds 250
  }
}
function FocusCode {
  if (-not $script:codeHwnd -or $script:codeHwnd -eq [IntPtr]::Zero) {
    $script:codeHwnd = [Win]::ByClassAndTitle('Chrome_WidgetWin_1','Visual Studio Code')
  }
  if ($script:codeHwnd -eq [IntPtr]::Zero) { Log 'CODE_HWND_MISSING'; return }
  [void][Win]::ForceForeground($script:codeHwnd)
  Start-Sleep -Milliseconds 500
}
function WaitCodeWindow {
  for ($i = 0; $i -lt 60; $i++) {
    $script:codeHwnd = [Win]::ByClassAndTitle('Chrome_WidgetWin_1','Visual Studio Code')
    if ($script:codeHwnd -ne [IntPtr]::Zero) { break }
    Start-Sleep -Milliseconds 500
  }
  if ($script:codeHwnd -eq [IntPtr]::Zero) { Log 'CODE_WINDOW_NOT_FOUND'; return }
  [void][Win]::ShowWindow($script:codeHwnd, 3)
  Start-Sleep -Milliseconds 500
  for ($sz = 0; $sz -lt 3; $sz++) {
    [void][Win]::SetWindowPos($script:codeHwnd, [IntPtr]::Zero, 0, 0, 1920, 1040, 0x40)
    Start-Sleep -Milliseconds 700
  }
  FocusCode
  [System.Windows.Forms.SendKeys]::SendWait('{F11}')
  Start-Sleep -Milliseconds 2000
  FocusCode
  $rr = New-Object 'Win+RECT'
  [void][Win]::GetWindowRect($script:codeHwnd, [ref]$rr)
  Log ('CODEWINDOW=' + $rr.Left + ',' + $rr.Top + ',' + $rr.Right + ',' + $rr.Bottom + ' HWND=' + $script:codeHwnd + ' TITLE=' + [Win]::TitleOf($script:codeHwnd))
  [System.Windows.Forms.SendKeys]::SendWait('{ESC}')
  Start-Sleep -Milliseconds 600
  [System.Windows.Forms.SendKeys]::SendWait('{ESC}')
  Start-Sleep -Milliseconds 600
}
function Shot([string]$name) {
  Add-Type -AssemblyName System.Drawing
  $bmp = New-Object System.Drawing.Bitmap 1920,1080
  $g = [System.Drawing.Graphics]::FromImage($bmp)
  $g.CopyFromScreen(0, 0, 0, 0, $bmp.Size)
  $bmp.Save((Join-Path $OutDir $name), [System.Drawing.Imaging.ImageFormat]::Png)
  $g.Dispose(); $bmp.Dispose()
  Log ('SHOT=' + $name + ' T=' + (Now))
}

# ---------------- file line check, ported from main's harness ----------------
# Byte counts are not evidence: a file that should be five lines and came out as one
# still has a plausible size. Compare the lines themselves, count and text.
$script:fileCheck = 0
$script:fileFail = 0
function Check-Lines([string]$path, $want) {
  if (-not $path -or -not $want) { return }
  $script:fileCheck++
  if (-not (Test-Path -LiteralPath $path)) { $script:fileFail++; Log ('LINEMISMATCH=' + $path + ' missing'); return }
  $got = ([System.IO.File]::ReadAllText($path)) -replace "`r`n","`n"
  $gl = $got.TrimEnd("`n") -split "`n"
  $wl = @($want)
  if ($gl.Count -ne $wl.Count) {
    $script:fileFail++
    Log ('LINEMISMATCH=' + $path + ' lines want=' + $wl.Count + ' got=' + $gl.Count)
    return
  }
  for ($i = 0; $i -lt $wl.Count; $i++) {
    if ($gl[$i] -ne $wl[$i]) {
      $script:fileFail++
      Log ('LINEMISMATCH=' + $path + ' line' + ($i + 1) + ' want[' + $wl[$i] + '] got[' + $gl[$i] + ']')
      return
    }
  }
  Log ('LINEOK=' + $path + ' lines=' + $wl.Count)
}

$script:beatRows = @()
$script:stepRows = @()

foreach ($b in $beats) {
  $startAt = Now
  Log ("BEAT_START=" + $b.id + " AT=" + $startAt + " CUE=" + $b.cue + " SECONDS=" + $b.seconds)
  foreach ($st in $b.steps) {
    $verb = [string]$st[0]
    $t0 = Now
    if ($verb -eq 'clear') {
      $h = Raise ([string]$st[1]); [Keys]::PostText($h, 'clear', 30); Start-Sleep -Milliseconds 700
    } elseif ($verb -eq 'type') {
      $h = Raise ([string]$st[1]); $text = [string]$st[2]; $d = 45
      if ($st.Count -gt 3) { $d = [int]$st[3] }
      [Keys]::PostText($h, $text, $d); Start-Sleep -Milliseconds 350
      Log ('TYPED=' + $text + ' H=' + $h + ' TITLE=' + [Win]::TitleOf($h) + ' T=' + (Now))
    } elseif ($verb -eq 'key') {
      $h = Raise ([string]$st[1]); $k = [string]$st[2]
      if ($k -eq 'up') { [Keys]::PostKey($h, 0x26, 0x48, $true) }
      elseif ($k -eq 'enter') { [Keys]::PostKey($h, 13, 0x1C, $false) }
      elseif ($k -eq 'ctrlc') {
        $sent = $false
        for ($try = 0; $try -lt 3; $try++) {
          [void][Win]::ForceForeground($h); Start-Sleep -Milliseconds 400
          try { [Keys]::CtrlC($h); $sent = $true; Log ('CTRLC=ok try=' + $try); break }
          catch { Log ('CTRLC_RETRY=' + $try + ' ' + $_.Exception.Message) }
        }
        if (-not $sent) { [Keys]::PostChar($h, [char]3); Log 'CTRLC=fallback postchar 0x03' }
      }
      else { Log ('KEY_UNKNOWN=' + $k) }
      Start-Sleep -Milliseconds 400
      Log ('KEY=' + $k + ' T=' + (Now))
    } elseif ($verb -eq 'focus') {
      [void](Raise ([string]$st[1]))
    } elseif ($verb -eq 'hold') {
      Start-Sleep -Milliseconds ([int]$st[1])
    } elseif ($verb -eq 'pad') {
      $target = [double]$b.seconds + 2.0
      $now = (Now) - $startAt
      $wait = [math]::Round(($target - $now) * 1000)
      Log ('PAD_TARGET=' + $target + ' NOW_IN_BEAT=' + [math]::Round($now,3) + ' WAIT_MS=' + $wait)
      if ($wait -gt 0) { Start-Sleep -Milliseconds ([int]$wait) }
    } elseif ($verb -eq 'code') {
      $op = [string]$st[1]
      if ($op -eq 'wait') { WaitCodeWindow }
      elseif ($op -eq 'focus') { FocusCode }
      elseif ($op -eq 'fullscreen') {
        FocusCode
        [System.Windows.Forms.SendKeys]::SendWait('{F11}')
        Start-Sleep -Milliseconds 2200
        FocusCode
        [System.Windows.Forms.SendKeys]::SendWait('{ESC}')
        Start-Sleep -Milliseconds 500
        [System.Windows.Forms.SendKeys]::SendWait('{ESC}')
        Start-Sleep -Milliseconds 500
        $rr = New-Object 'Win+RECT'
        [void][Win]::GetWindowRect($script:codeHwnd, [ref]$rr)
        Log ('CODEWINDOW=' + $rr.Left + ',' + $rr.Top + ',' + $rr.Right + ',' + $rr.Bottom)
      }
      elseif ($op -eq 'newfile') { FocusCode; [System.Windows.Forms.SendKeys]::SendWait('^n'); Start-Sleep -Milliseconds 1200; Log 'GUI=newfile' }
      elseif ($op -eq 'type') { FocusCode; TypeInCode ([string]$st[2]); Start-Sleep -Milliseconds 400; Log ('GUI=type ' + ([string]$st[2] -replace "`n",' / ')) }
      elseif ($op -eq 'save') {
        $sp = [string]$st[2]; $lp = $sp -replace '/', '\'
        $w1 = 3500; $w2 = 1000; $w3 = 2500
        if ($st.Count -gt 3) { $w1 = [int]$st[3] }
        if ($st.Count -gt 4) { $w2 = [int]$st[4] }
        if ($st.Count -gt 5) { $w3 = [int]$st[5] }
        FocusCode
        for ($attempt = 1; $attempt -le 2; $attempt++) {
          [System.Windows.Forms.SendKeys]::SendWait('^s'); Start-Sleep -Milliseconds $w1
          TypeInCode $sp; Start-Sleep -Milliseconds $w2
          [System.Windows.Forms.SendKeys]::SendWait('{ENTER}'); Start-Sleep -Milliseconds $w3
          if (Test-Path -LiteralPath $lp) { Log ('GUI=save ' + $sp + ' attempt=' + $attempt + ' EXISTS=True'); break }
          Log ('GUI=save ' + $sp + ' attempt=' + $attempt + ' EXISTS=False')
          FocusCode; Start-Sleep -Milliseconds 800
          [System.Windows.Forms.SendKeys]::SendWait('{ESC}'); Start-Sleep -Milliseconds 800
        }
      }
      elseif ($op -eq 'key') { FocusCode; [System.Windows.Forms.SendKeys]::SendWait([string]$st[2]); Start-Sleep -Milliseconds 900; Log ('GUI=key ' + [string]$st[2]) }
      elseif ($op -eq 'probe') {
        for ($k = 0; $k -lt 3; $k++) {
          FocusCode
          [System.Windows.Forms.SendKeys]::SendWait('x')
          Start-Sleep -Milliseconds 450
          [System.Windows.Forms.SendKeys]::SendWait('^a')
          Start-Sleep -Milliseconds 250
          [System.Windows.Forms.SendKeys]::SendWait('^c')
          Start-Sleep -Milliseconds 350
          $pt = ''
          try { $pt = [string](Get-Clipboard -Raw) } catch { }
          Log ('PROBE attempt=' + ($k + 1) + ' len=' + $pt.Length + ' has_x=' + $pt.Contains('x'))
          if ($pt.Contains('x')) {
            [System.Windows.Forms.SendKeys]::SendWait('^z')
            Start-Sleep -Milliseconds 400
            [System.Windows.Forms.SendKeys]::SendWait('{ESC}')
            Start-Sleep -Milliseconds 300
            Log 'PROBE=ok keyboard reaches the editor'
            break
          }
          FocusCode
          [Win]::Click(760, 400)
          Start-Sleep -Milliseconds 900
          Log ('PROBE retry ' + ($k + 2))
        }
      }
      elseif ($op -eq 'goto') { FocusCode; [System.Windows.Forms.SendKeys]::SendWait('^g'); Start-Sleep -Milliseconds 900; TypeInCode ([string]$st[2]); Start-Sleep -Milliseconds 600; [System.Windows.Forms.SendKeys]::SendWait('{ENTER}'); Start-Sleep -Milliseconds 900; Log ('GUI=goto ' + [string]$st[2]) }
      elseif ($op -eq 'quickopen') { FocusCode; [System.Windows.Forms.SendKeys]::SendWait('^p'); Start-Sleep -Milliseconds 1000; TypeInCode ([string]$st[2]); Start-Sleep -Milliseconds 900; [System.Windows.Forms.SendKeys]::SendWait('{ENTER}'); Start-Sleep -Milliseconds 1800; Log ('GUI=quickopen ' + [string]$st[2]) }
      elseif ($op -eq 'click') { FocusCode; [Win]::Click([int]$st[2], [int]$st[3]); Start-Sleep -Milliseconds 1000; Log ('GUI=click ' + $st[2] + ',' + $st[3]) }
      elseif ($op -eq 'waitms') { Start-Sleep -Milliseconds ([int]$st[2]); Log ('GUI=waitms ' + $st[2]) }
      elseif ($op -eq 'shot') { Shot ([string]$st[2]) }
      else { Log ('CODE_UNKNOWN=' + $op) }
    } elseif ($verb -eq 'shot') {
      Shot ([string]$st[1])
    } else { Log ('STEP_UNKNOWN=' + $verb) }
    $script:stepRows += ("| {0} | {1} | {2} | {3} |" -f $b.id, $verb, $t0, ((($st | Select-Object -Skip 1) -join ' ')))
  }
  if ($b.verify) {
    $vp = [string]$b.verify
    try {
      $bytes = [System.IO.File]::ReadAllBytes($vp)
      $crn = ($bytes | Where-Object { $_ -eq 13 }).Count
      $txt = [System.Text.Encoding]::UTF8.GetString($bytes)
      Log ('VERIFY=' + $vp + ' BYTES=' + $bytes.Length + ' CR=' + $crn + ' CONTENT=' + ($txt -replace "`r?`n", ' / '))
    } catch { Log ('VERIFY=fail ' + $vp + ' ' + $_.Exception.Message) }
  }
  if ($b.expectPath -and $b.expectLines) { Check-Lines ([string]$b.expectPath) @($b.expectLines) }
  if ($b.expectGitLog) {
    $gb = 'C:\Program Files\Git\bin\bash.exe'
    $want = @($b.expectGitLog)
    $o = & $gb -c ("cd /c/course/04/orders-report && git log --oneline") 2>&1
    $got = @($o | ForEach-Object { [string]$_ })
    $script:fileCheck++
    $ok = $true
    for ($i = 0; $i -lt $want.Count; $i++) {
      if (-not $got[$i] -or -not $got[$i].Contains([string]$want[$i])) { $ok = $false }
    }
    if ($ok) { Log ('GITOK=' + ($want -join ' | ')) }
    else { $script:fileFail++; Log ('GITMISMATCH want[' + ($want -join ' | ') + '] got[' + (($got | Select-Object -First ($want.Count + 1)) -join ' | ') + ']') }
  }
  $script:beatRows += ("| {0} | {1} | {2} |" -f $b.id, $startAt, (($b.steps | ForEach-Object { $_ -join ' ' }) -join ' ; '))
  Log ('BEAT_END=' + $b.id + ' AT=' + (Now))
}
Start-Sleep -Milliseconds 800

# ---------------- state: the repository itself ----------------
$repo = 'C:\course\04\orders-report'
$gb = 'C:\Program Files\Git\bin\bash.exe'
function GitState([string]$what, [string]$cmd) {
  $o = & $gb -c ("cd /c/course/04/orders-report && " + $cmd) 2>&1
  Log ('STATE=' + $what + ' :: ' + (($o | Out-String).Trim() -replace "`r?`n", ' / '))
}
GitState 'HEAD' 'git rev-parse --abbrev-ref HEAD'
GitState 'COMMITS' 'git rev-list --count HEAD'
GitState 'TRACKED' 'git ls-files'
GitState 'ENV_TRACKED' 'git ls-files --error-unmatch .env 2>&1 || echo NOT_TRACKED'
GitState 'ENV_HISTORY' 'git log --all --oneline -- .env | wc -l'
GitState 'IGNORED' 'git check-ignore .env'
GitState 'STATUS' 'git status --porcelain | wc -l'
GitState 'REPORT' 'python scripts/report.py'
Log ('FILECHECK=' + $script:fileCheck + ' FAILS=' + $script:fileFail)
foreach ($pth in @('C:\course\04\orders-report\.git\HEAD','C:\course\04\orders-report\scripts\report.py','C:\course\04\leak-test\.env')) {
  if (Test-Path -LiteralPath $pth) { Log ('EXISTS=' + $pth + ' BYTES=' + (Get-Item -LiteralPath $pth).Length) } else { Log ('MISSING=' + $pth) }
}

for ($i = 0; $i -lt 3; $i++) { try { $rec.StandardInput.WriteLine('q'); $rec.StandardInput.Flush() } catch {}; if ($rec.WaitForExit(15000)) { break } }
if (-not $rec.HasExited) { try { $rec.Kill() } catch {}; Start-Sleep -Seconds 2 }
$mkvLen = 0
if (Test-Path $mkv) { $mkvLen = (Get-Item $mkv).Length }
Log ("REC_EXITED=" + $rec.HasExited + " MKV_BYTES=" + $mkvLen)
if ($mkvLen -lt 10000) { throw 'RECORDER_EMPTY' }

$take = Join-Path $OutDir ($Clips + '.mp4')
& $ffmpeg -hide_banner -loglevel error -y -i $mkv -c copy -movflags +faststart $take 2>&1 | ForEach-Object { Log ("REMUX=" + $_) }
if (-not (Test-Path $take)) { throw 'TAKE_MISSING' }
$dur = [double](& ffprobe -v error -show_entries format=duration -of csv=p=0 $take)
$probe = (& ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0 $take | Out-String).Trim()
Log ("TAKE=" + $take + " BYTES=" + (Get-Item $take).Length + " DURATION=" + $dur + " DIMS=" + $probe)

$bf = Join-Path $OutDir 'BEATS.md'
$head = "| beat | starts at (s) | steps |`r`n|---|---|---|"
[IO.File]::WriteAllText($bf, $head + "`r`n" + (($script:beatRows) -join "`r`n") + "`r`n", [Text.UTF8Encoding]::new($false))
$sf = Join-Path $OutDir 'STEPS.md'
[IO.File]::WriteAllText($sf, "| beat | verb | at (s) | args |`r`n|---|---|---|---|`r`n" + (($script:stepRows) -join "`r`n") + "`r`n", [Text.UTF8Encoding]::new($false))
Log 'BEATS_WRITTEN'

try { Stop-Transcript | Out-Null } catch { }
Log 'L4-CAPTURE-DONE'
