param(
  [string]$Mode = 'SESSION',
  [string]$OutDir = 'out',
  [int]$FontPx = 22,
  [string]$Face = 'Consolas'
)
# Lecture 3 capture: two Git Bash windows side by side (A = the system, B = the client),
# one uninterrupted take, beats driven from out/BEATSET.json.
$ErrorActionPreference = 'Stop'
New-Item -ItemType Directory -Force $OutDir | Out-Null
$script:runLog = Join-Path $OutDir ("run-" + $env:GITHUB_RUN_ID + ".log")
try { Start-Transcript -Path $script:runLog -Force | Out-Null } catch { }
$script:logFile = [System.IO.Path]::GetFullPath((Join-Path $OutDir ("capture-" + $env:GITHUB_RUN_ID + ".log")))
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
  public static string Modes() {
    System.Text.StringBuilder sb = new System.Text.StringBuilder();
    DEVMODE dm = new DEVMODE(); dm.dmSize = (short)Marshal.SizeOf(typeof(DEVMODE));
    int i = 0;
    while (EnumDisplaySettings(null, i, ref dm)) { sb.Append(dm.dmPelsWidth + "x" + dm.dmPelsHeight + " "); i++; if (i > 400) break; }
    return sb.ToString();
  }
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
$rc = [Disp]::SetMode(1920, 1080)
Add-Type -AssemblyName System.Windows.Forms
Start-Sleep -Milliseconds 800
$scr = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds
Log ("DISP_RC=" + $rc + " SCREEN=" + $scr.Width + "x" + $scr.Height)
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
Log ('BEATSET=' + $bs.session + ' BEATS=' + $beats.Count)

# ---------------- stage C:\course\03 for part two ----------------
$proj = 'C:\course'
$p3 = Join-Path $proj '03'
$u = New-Object System.Text.UTF8Encoding($false)
foreach ($d in @('scripts','logs')) { New-Item -ItemType Directory -Force (Join-Path $p3 $d) | Out-Null }
Log 'STAGE=C:\course\03 scripts, logs'
$boot = Join-Path $proj 'l3p2boot'
New-Item -ItemType Directory -Force $boot | Out-Null
foreach ($f in @('lec3p2-start.py','orders_api.py','check_api.py','camera_api.py')) {
  Copy-Item (Join-Path (Get-Location) ('assets/l3p2/' + $f)) (Join-Path $boot $f) -Force
}
Log ('STAGE=assets/l3p2 into ' + $boot)
Push-Location $p3
try {
  & $pyExe (Join-Path $boot 'lec3p2-start.py') 2>&1 | ForEach-Object { Log ('START=' + $_) }
} catch { Log ('START=fail ' + $_.Exception.Message) }
Pop-Location

# the saved answer from part one (cue 33) is on disk before the take: real request, real file
$bootLog = Join-Path $boot 'api-boot.log'
$pBoot = Start-Process -FilePath $pyExe -ArgumentList 'scripts/orders_api.py' -WorkingDirectory $p3 -WindowStyle Hidden -RedirectStandardOutput $bootLog -PassThru
Start-Sleep -Seconds 2
try {
  $r = Invoke-WebRequest -UseBasicParsing -Uri 'http://localhost:8000/orders/1001' -TimeoutSec 5
  Log ('BOOTAPI=ok status=' + $r.StatusCode + ' pid=' + $pBoot.Id)
} catch { Log ('BOOTAPI=fail ' + $_.Exception.Message) }
$saved = Join-Path $p3 'logs\order_1007.txt'
if (-not (Test-Path -LiteralPath $saved)) {
  & curl.exe -s -i 'http://localhost:8000/orders/1007' | Out-File -LiteralPath $saved -Encoding ascii
  Log ('STAGE=saved answer ' + $saved + ' BYTES=' + (Get-Item $saved).Length)
} else { Log ('STAGE=saved answer kept ' + $saved) }
Stop-Process -Id $pBoot.Id -Force -ErrorAction SilentlyContinue
Start-Sleep -Milliseconds 800
Log 'STAGE=api stopped again: page 3-P02 starts it on camera'

# ---------------- VS Code (portable build: the runner image has no code on PATH) ----------------
$vscDir = Join-Path $proj 'vscode'
$codeExe = Join-Path $vscDir 'Code.exe'
if (-not (Test-Path -LiteralPath $codeExe)) {
  $vzip = Join-Path $env:TEMP 'vscode-win-x64.zip'
  if (-not (Test-Path -LiteralPath $vzip)) {
    try {
      Invoke-WebRequest -UseBasicParsing -Uri 'https://update.code.visualstudio.com/latest/win32-x64-archive/stable' -OutFile $vzip -TimeoutSec 900
      Log ('VSCODE_ZIP=' + $vzip + ' BYTES=' + (Get-Item $vzip).Length)
    } catch { Log ('VSCODE_ZIP_FAIL=' + $_.Exception.Message) }
  }
  if (Test-Path -LiteralPath $vzip) {
    Expand-Archive -LiteralPath $vzip -DestinationPath $vscDir -Force
  }
}
Log ('VSCODE=' + $codeExe + ' exists=' + (Test-Path -LiteralPath $codeExe))
if (-not (Test-Path -LiteralPath $codeExe)) { throw 'VSCODE_NOT_INSTALLED' }
$script:codeExe = $codeExe
$script:pyExe = $pyExe
$script:courseDir = $p3
$userDir = Join-Path $env:APPDATA 'Code\User'
New-Item -ItemType Directory -Force $userDir | Out-Null
$settingsJson = '{"telemetry.telemetryLevel":"off","workbench.startupEditor":"none","workbench.welcomePage.walkthroughs.openOnInstall":false,"workbench.tips.enabled":false,"security.workspace.trust.enabled":false,"window.restoreWindows":"none","editor.minimap.enabled":false,"editor.fontSize":15,"workbench.colorTheme":"Default Dark Modern","explorer.confirmDelete":false,"chat.disableAIFeatures":true,"github.copilot.enable":false,"chat.commandCenter.enabled":false,"workbench.secondarySideBar.defaultVisibility":"hidden"}'
[System.IO.File]::WriteAllText((Join-Path $userDir 'settings.json'), $settingsJson, $u)
Log ('VSCODE_SETTINGS=' + (Join-Path $userDir 'settings.json'))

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
$rc = "PS1='\[\e[1;32m\]\w\[\e[0m\] \$ '`ncd $startDir`n"
[System.IO.File]::WriteAllText((Join-Path $proj '.rc'), $rc, $u)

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
  [StructLayout(LayoutKind.Sequential)] public struct RECT { public int Left, Top, Right, Bottom; }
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
  public static int HideExcept(IntPtr keep1, IntPtr keep2) {
    int n = 0;
    EnumWindows(delegate(IntPtr h, IntPtr l) {
      if (h == keep1 || h == keep2) return true;
      if (!IsWindowVisible(h)) return true;
      StringBuilder c = new StringBuilder(256); GetClassName(h, c, 256);
      string cls = c.ToString();
      if (cls == "Progman" || cls == "WorkerW" || cls == "Shell_TrayWnd") return true;
      ShowWindow(h, 0); n++;
      return true;
    }, IntPtr.Zero);
    return n;
  }
  public static List<string> AllTitles() {
    List<string> res = new List<string>();
    EnumWindows(delegate(IntPtr h, IntPtr l) {
      if (!IsWindowVisible(h)) return true;
      StringBuilder c = new StringBuilder(256); GetClassName(h, c, 256);
      StringBuilder t = new StringBuilder(256); GetWindowText(h, t, 256);
      res.Add(c.ToString() + ':' + t.ToString());
      return true;
    }, IntPtr.Zero);
    return res;
  }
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
  public static void PostKey(IntPtr h, int vk, int scan, bool extended) {
    long lp = 1 | ((long)scan << 16) | (extended ? (1L << 24) : 0L);
    PostMessageW(h, 0x0100, (IntPtr)vk, (IntPtr)lp);
    Thread.Sleep(60);
    PostMessageW(h, 0x0101, (IntPtr)vk, (IntPtr)(lp | (1L << 30) | (1L << 31)));
  }
  static void Press(IntPtr target, ushort vk, ushort scan, uint flags) {
    IntPtr fg = GetForegroundWindow();
    uint a1, a2;
    GetWindowThreadProcessId(target, out a1);
    GetWindowThreadProcessId(fg, out a2);
    if (fg != target && a1 != a2) throw new InvalidOperationException("window lost focus");
    INPUT[] a = new INPUT[2];
    a[0].Type = a[1].Type = 1;
    a[0].Key.Vk = a[1].Key.Vk = vk;
    a[0].Key.Scan = a[1].Key.Scan = scan;
    a[0].Key.Flags = flags;
    a[1].Key.Flags = flags | 2;
    if (SendInput(2, a, Marshal.SizeOf(typeof(INPUT))) != 2) throw new Win32Exception(Marshal.GetLastWin32Error(), "SendInput rejected");
  }
  public static void CtrlC(IntPtr target) {
    IntPtr fg = GetForegroundWindow();
    uint a1, a2;
    GetWindowThreadProcessId(target, out a1);
    GetWindowThreadProcessId(fg, out a2);
    if (fg != target && a1 != a2) { Console.WriteLine("CTRLC_FOCUS=fgsame=" + (a1 == a2) + " fg=" + fg + " target=" + target); }
    INPUT[] a = new INPUT[4];
    for (int i = 0; i < 4; i++) { a[i].Type = 1; }
    a[0].Key.Vk = 0x11; a[0].Key.Scan = 0x1D;
    a[1].Key.Vk = 0x43; a[1].Key.Scan = 0x2E;
    a[2].Key.Vk = 0x43; a[2].Key.Scan = 0x2E; a[2].Key.Flags = 2;
    a[3].Key.Vk = 0x11; a[3].Key.Scan = 0x1D; a[3].Key.Flags = 2;
    if (SendInput(4, a, Marshal.SizeOf(typeof(INPUT))) != 4) throw new Win32Exception(Marshal.GetLastWin32Error(), "CtrlC rejected");
  }
}
'@

Add-Type -TypeDefinition @'
using System;
using System.Runtime.InteropServices;
public class W2 {
  [StructLayout(LayoutKind.Sequential)] public struct POINT { public int X, Y; }
  [DllImport("user32.dll")] public static extern bool ClientToScreen(IntPtr h, ref POINT p);
  [DllImport("user32.dll")] public static extern bool SetCursorPos(int x, int y);
  [DllImport("user32.dll")] public static extern void mouse_event(uint f, uint dx, uint dy, uint d, UIntPtr e);
  public static int[] ClientOrigin(IntPtr h) { POINT p = new POINT(); p.X = 0; p.Y = 0; ClientToScreen(h, ref p); return new int[] { p.X, p.Y }; }
  public static void Click(int x, int y) {
    SetCursorPos(x, y); System.Threading.Thread.Sleep(150);
    mouse_event(0x0002, 0, 0, 0, UIntPtr.Zero); System.Threading.Thread.Sleep(80);
    mouse_event(0x0004, 0, 0, 0, UIntPtr.Zero);
  }
}
'@

Add-Type -TypeDefinition @'
using System;
using System.Runtime.InteropServices;
using System.Threading;
public class Keys2 {
  [StructLayout(LayoutKind.Sequential)] public struct KEYBDINPUT { public ushort Vk, Scan; public uint Flags, Time; public UIntPtr ExtraInfo; }
  [StructLayout(LayoutKind.Explicit, Size=40)] public struct INPUT { [FieldOffset(0)] public uint Type; [FieldOffset(8)] public KEYBDINPUT Key; }
  [DllImport("user32.dll", SetLastError=true)] static extern uint SendInput(uint n, INPUT[] r, int cb);
  static void Send(INPUT[] a) { if (SendInput((uint)a.Length, a, Marshal.SizeOf(typeof(INPUT))) != a.Length) throw new Exception("SendInput rejected"); }
  static INPUT U(ushort vk, ushort scan, uint flags) { INPUT i = new INPUT(); i.Type = 1; i.Key.Vk = vk; i.Key.Scan = scan; i.Key.Flags = flags; return i; }
  [DllImport("user32.dll")] static extern short VkKeyScan(char ch);
  [DllImport("user32.dll")] static extern uint MapVirtualKey(uint code, uint mapType);
  public static void TypeKeys(string s, int delay) {
    foreach (char c in s) {
      short v = VkKeyScan(c);
      if (v == -1) continue;
      ushort vk = (ushort)(v & 0xFF);
      bool shift = ((v >> 8) & 1) == 1;
      ushort scan = (ushort)MapVirtualKey(vk, 0);
      if (shift) {
        INPUT[] a = new INPUT[4];
        a[0] = U(0x10, 0x2A, 0); a[1] = U(vk, scan, 0); a[2] = U(vk, scan, 2); a[3] = U(0x10, 0x2A, 2);
        Send(a);
      } else {
        INPUT[] a = new INPUT[2]; a[0] = U(vk, scan, 0); a[1] = U(vk, scan, 2);
        Send(a);
      }
      Thread.Sleep(delay);
    }
  }
  public static void Text(string s, int delay) {
    foreach (char c in s) {
      INPUT[] a = new INPUT[2];
      a[0] = U(0, (ushort)c, 4); a[1] = U(0, (ushort)c, 6);
      Send(a); Thread.Sleep(delay);
    }
  }
  public static void Vk(ushort vk, ushort scan, int delay) {
    INPUT[] a = new INPUT[2]; a[0] = U(vk, scan, 0); a[1] = U(vk, scan, 2);
    Send(a); Thread.Sleep(delay);
  }
  public static void Ctrl(ushort vk, ushort scan, int delay) {
    INPUT[] a = new INPUT[4];
    a[0] = U(0x11, 0x1D, 0); a[1] = U(vk, scan, 0); a[2] = U(vk, scan, 2); a[3] = U(0x11, 0x1D, 2);
    Send(a); Thread.Sleep(delay);
  }
  public static void CtrlShift(ushort vk, ushort scan, int delay) {
    INPUT[] a = new INPUT[6];
    a[0] = U(0x11, 0x1D, 0); a[1] = U(0x10, 0x2A, 0); a[2] = U(vk, scan, 0);
    a[3] = U(vk, scan, 2); a[4] = U(0x10, 0x2A, 2); a[5] = U(0x11, 0x1D, 2);
    Send(a); Thread.Sleep(delay);
  }
  public static void CtrlAlt(ushort vk, ushort scan, int delay) {
    INPUT[] a = new INPUT[6];
    a[0] = U(0x11, 0x1D, 0); a[1] = U(0x12, 0x38, 0); a[2] = U(vk, scan, 0);
    a[3] = U(vk, scan, 2); a[4] = U(0x12, 0x38, 2); a[5] = U(0x11, 0x1D, 2);
    Send(a); Thread.Sleep(delay);
  }
  public static void ShiftVk(ushort vk, ushort scan, int delay) {
    INPUT[] a = new INPUT[4];
    a[0] = U(0x10, 0x2A, 0); a[1] = U(vk, scan, 0); a[2] = U(vk, scan, 2); a[3] = U(0x10, 0x2A, 2);
    Send(a); Thread.Sleep(delay);
  }
}
'@

$env:PATH = "$target;" + $env:PATH
$env:TERM = 'xterm-256color'

# ---------------- part two: two Git Bash windows filling the screen box ----------------
# The page's screen box is x120..1800, y190..830 (1680x640). Window 1 fills the left half,
# window 2 the right half, both 640 tall, so their client areas meet at x=960 with no gap.
$script:BOXX = 120; $script:BOXY = 190; $script:BOXW = 1680; $script:BOXH = 640
$script:HALF = 840

function FitClient([IntPtr]$h, [int]$x, [int]$y, [int]$w, [int]$ht) {
  [void][Win]::ShowWindow($h, 9)
  Start-Sleep -Milliseconds 200
  for ($i = 0; $i -lt 4; $i++) {
    $org = [W2]::ClientOrigin($h)
    $cr = New-Object 'Win+RECT'; [void][Win]::GetClientRect($h, [ref]$cr)
    $cw = $cr.Right - $cr.Left; $ch = $cr.Bottom - $cr.Top
    $wr = New-Object 'Win+RECT'; [void][Win]::GetWindowRect($h, [ref]$wr)
    $ow = $wr.Right - $wr.Left; $oh = $wr.Bottom - $wr.Top
    if ($org[0] -eq $x -and $org[1] -eq $y -and $cw -eq $w -and $ch -eq $ht) { break }
    $nx = $wr.Left + ($x - $org[0])
    $ny = $wr.Top + ($y - $org[1])
    [void][Win]::SetWindowPos($h, [IntPtr]::Zero, $nx, $ny, ($ow + ($w - $cw)), ($oh + ($ht - $ch)), 0x40)
    Start-Sleep -Milliseconds 300
  }
  $org = [W2]::ClientOrigin($h)
  $cr = New-Object 'Win+RECT'; [void][Win]::GetClientRect($h, [ref]$cr)
  return ('CLIENT_AT=' + $org[0] + ',' + $org[1] + ' SIZE=' + ($cr.Right - $cr.Left) + 'x' + ($cr.Bottom - $cr.Top))
}

$pA = Start-Process $mintty -ArgumentList @('--title','L3-A','--size','100,38','-e',$runnerCmd) -PassThru -ErrorAction Stop
Log ('MINTTY_A_PID=' + $pA.Id)
$hA = [IntPtr]::Zero
for ($i = 0; $i -lt 40; $i++) { $hA = [Win]::ByClassAndTitle('mintty','L3-A'); if ($hA -ne [IntPtr]::Zero) { break }; Start-Sleep -Milliseconds 300 }
if ($hA -eq [IntPtr]::Zero) { throw 'WINDOW_A_NOT_FOUND' }
[void][Win]::ShowWindow($hA, 9)
Start-Sleep -Milliseconds 800
Log ('A_FIT=' + (FitClient $hA $script:BOXX $script:BOXY $script:HALF $script:BOXH))

$pB = Start-Process $mintty -ArgumentList @('--title','L3-B','--size','100,38','-e',$runnerCmd) -PassThru -ErrorAction Stop
$hB = [IntPtr]::Zero
for ($i = 0; $i -lt 40; $i++) { $hB = [Win]::ByClassAndTitle('mintty','L3-B'); if ($hB -ne [IntPtr]::Zero) { break }; Start-Sleep -Milliseconds 300 }
if ($hB -eq [IntPtr]::Zero) { throw 'WINDOW_B_NOT_FOUND' }
[void][Win]::ShowWindow($hB, 9)
Start-Sleep -Milliseconds 800
Log ('B_FIT=' + (FitClient $hB ($script:BOXX + $script:HALF) $script:BOXY $script:HALF $script:BOXH))
Log ('HIDDEN=' + [Win]::HideExcept($hA, $hB))
Start-Sleep -Milliseconds 600
$script:hA = $hA
$script:hB = $hB
$cr = New-Object 'Win+RECT'
[void][Win]::GetClientRect($hA, [ref]$cr)
$cwA = $cr.Right - $cr.Left; $chA = $cr.Bottom - $cr.Top
$cellW = [math]::Round($cwA / 100.0, 2); $cellH = [math]::Round($chA / 38.0, 2)
Log ("A_CLIENT=" + $cwA + "x" + $chA + " CELL=" + $cellW + "x" + $cellH + " TITLE=" + [Win]::TitleOf($hA))
[Keys]::PostText($hA, 'clear', 30)
Start-Sleep -Milliseconds 300
[Keys]::PostText($hB, 'clear', 30)
Start-Sleep -Milliseconds 600

# ---------------- record ----------------
$mkv = Join-Path $OutDir 'L3-raw.mkv'
if (Test-Path $mkv) { Remove-Item $mkv -Force }
$psi = New-Object System.Diagnostics.ProcessStartInfo
$psi.FileName = $ffmpeg
$psi.Arguments = "-hide_banner -y -f gdigrab -framerate 15 -i desktop -fps_mode cfr -r 30 -pix_fmt yuv420p -c:v libx264 -preset veryfast -crf 20 `"$mkv`""
$psi.UseShellExecute = $false
$psi.RedirectStandardInput = $true
$script:recStart = Get-Date
$rec = [System.Diagnostics.Process]::Start($psi)
Start-Sleep -Seconds 3
if ($rec.HasExited) { throw ("RECORDER_EARLY_EXIT: " + $rec.ExitCode) }
Log 'REC=started'
Start-Sleep -Milliseconds 800

function Now { return [math]::Round(((Get-Date) - $script:recStart).TotalSeconds, 3) }
function WinOf([string]$n) {
  if ($n -eq 'A') { if ($script:hA -and $script:hA -ne [IntPtr]::Zero) { return $script:hA }; return [Win]::ByClassAndTitle('mintty','L3-A') }
  if ($script:hB -and $script:hB -ne [IntPtr]::Zero) { return $script:hB }
  return [Win]::ByClassAndTitle('mintty','L3-B')
}
function Raise([string]$n) { $h = WinOf $n; if ($h -ne [IntPtr]::Zero) { [void][Win]::ForceForeground($h); Start-Sleep -Milliseconds 400 }; return $h }
function Kill8000 {
  try {
    $conn = Get-NetTCPConnection -LocalPort 8000 -State Listen -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($conn) { Stop-Process -Id $conn.OwningProcess -Force -ErrorAction SilentlyContinue; Log ('KILL8000=pid ' + $conn.OwningProcess) } else { Log 'KILL8000=none' }
  } catch { Log ('KILL8000=fail ' + $_.Exception.Message) }
}
$script:beatRows = @()
$script:stepRows = @()

$loopBeats = $beats
if ($Mode -eq 'PROBE') {
  $loopBeats = @()
  Add-Type -AssemblyName System.Drawing
  function Shot([string]$name) {
    $bmp = New-Object System.Drawing.Bitmap 1920,1080
    $g = [System.Drawing.Graphics]::FromImage($bmp)
    $g.CopyFromScreen(0, 0, 0, 0, $bmp.Size)
    $bmp.Save($name, [System.Drawing.Imaging.ImageFormat]::Png)
    $g.Dispose(); $bmp.Dispose()
    Log ('SHOT=' + $name)
  }
  $hA = Raise 'A'; [Keys]::PostText($hA, 'echo A-ok', 30); Start-Sleep -Milliseconds 1500
  $pB = Start-Process $mintty -ArgumentList @('--title','L3-B','--size','90,29','-e',$runnerCmd) -PassThru -ErrorAction Stop
  $hB = [IntPtr]::Zero
  for ($i = 0; $i -lt 40; $i++) { $hB = [Win]::ByClassAndTitle('mintty','L3-B'); if ($hB -ne [IntPtr]::Zero) { break }; Start-Sleep -Milliseconds 250 }
  if ($hB -eq [IntPtr]::Zero) { throw 'WINDOW_B_NOT_FOUND' }
  Start-Sleep -Milliseconds 900
  [void][Win]::SetWindowPos($hB, [IntPtr]::Zero, 700, 0, 1220, 1040, 0x40)
  Start-Sleep -Milliseconds 700
  Log ('PROBE_B_READY T=' + (Now))
  [void][Win]::ForceForeground($hB); Start-Sleep -Milliseconds 400
  [Keys]::PostText($hB, 'echo B-ok', 30); Start-Sleep -Milliseconds 1500
  [Keys]::PostText($hB, 'python -c "import time; time.sleep(30)"', 30); Start-Sleep -Milliseconds 3000
  Log ('PROBE_CTRLC_AT=' + (Now))
  [void][Win]::ForceForeground($hB); Start-Sleep -Milliseconds 300
  try { [Keys]::CtrlC($hB); Log 'PROBE_CTRLC=sent' } catch { Log ('PROBE_CTRLC=fail ' + $_.Exception.Message) }
  Start-Sleep -Milliseconds 1500
  [Keys]::PostText($hB, 'echo one', 30); Start-Sleep -Milliseconds 1200
  [Keys]::PostKey($hB, 0x26, 0x48, $true); Start-Sleep -Milliseconds 600
  [Keys]::PostKey($hB, 13, 0x1C, $false); Start-Sleep -Milliseconds 1800
  Log ('PROBE_UP_DONE T=' + (Now))
  [void][Win]::ForceForeground($hA); Start-Sleep -Milliseconds 400
  Shot (Join-Path $OutDir 'L3-PROBE-A.png')
  [void][Win]::ForceForeground($hB); Start-Sleep -Milliseconds 400
  Shot (Join-Path $OutDir 'L3-PROBE-B.png')
  Start-Sleep -Seconds 1
}

function VsCodeWin {
  $h = [Win]::ByClassAndTitle('Chrome_WidgetWin_1','Visual Studio Code')
  if ($h -eq [IntPtr]::Zero) { $h = [Win]::ByClassAndTitle('Chrome_WidgetWin_1','course') }
  return $h
}
function RunPy([string]$args2) {
  Push-Location $script:courseDir
  try {
    $out = (& $script:pyExe $args2 2>&1 | Out-String)
    Log ('RUNPY=' + $args2 + ' OUT=' + ($out -replace "`r?`n", ' / '))
  } catch { Log ('RUNPY_FAIL=' + $args2 + ' ' + $_.Exception.Message) }
  finally { Pop-Location }
}
function StartApiHidden {
  $p = Start-Process -FilePath $script:pyExe -ArgumentList 'scripts/orders_api.py' -WorkingDirectory $script:courseDir -WindowStyle Hidden -PassThru
  Log ('STARTAPI pid=' + $p.Id)
  Start-Sleep -Seconds 2
}

foreach ($b in $loopBeats) {
  $startAt = Now
  Log ("BEAT_START=" + $b.id + " AT=" + $startAt)
  foreach ($st in $b.steps) {
    $verb = [string]$st[0]
    $t0 = Now
    if ($verb -eq 'clear') {
      $h = Raise ([string]$st[1]); [Keys]::PostText($h, 'clear', 30); Start-Sleep -Milliseconds 700
    } elseif ($verb -eq 'type') {
      $h = Raise ([string]$st[1]); $text = [string]$st[2]; $d = 45
      if ($st.Count -gt 3) { $d = [int]$st[3] }
      [Keys]::PostText($h, $text, $d); Start-Sleep -Milliseconds 400
      Log ('TYPED=' + $text + ' H=' + $h + ' TITLE=' + [Win]::TitleOf($h) + ' T=' + (Now))
    } elseif ($verb -eq 'key') {
      $h = Raise ([string]$st[1]); $k = [string]$st[2]
      if ($k -eq 'up') { [Keys]::PostKey($h, 0x26, 0x48, $true) }
      elseif ($k -eq 'enter') { [Keys]::PostKey($h, 13, 0x1C, $false) }
      elseif ($k -eq 'ctrlc') {
        $sent = $false
        for ($try = 0; $try -lt 4; $try++) {
          [void][Win]::ForceForeground($h); Start-Sleep -Milliseconds 500
          try { [Keys]::CtrlC($h); $sent = $true; Log ('CTRLC=ok try=' + $try); break }
          catch { Log ('CTRLC_RETRY=' + $try + ' ' + $_.Exception.Message) }
        }
        if (-not $sent) { [Keys]::PostChar($h, [char]3); Log 'CTRLC=fallback postchar 0x03' }
      }
      else { Log ('KEY_UNKNOWN=' + $k) }
      Start-Sleep -Milliseconds 400
      Log ('KEY=' + $k + ' T=' + (Now))
    } elseif ($verb -eq 'focus') {
      Raise ([string]$st[1])
    } elseif ($verb -eq 'fitbox') {
      $nm = [string]$st[1]; $x = [int]$st[2]; $w = [int]$st[3]
      $h = WinOf $nm
      Log ('FITBOX=' + $nm + ' ' + (FitClient $h $x $script:BOXY $w $script:BOXH) + ' T=' + (Now))
    } elseif ($verb -eq 'launchV') {
      $path = [string]$st[1]
      Start-Process -FilePath $script:codeExe -ArgumentList @('-n',$path) | Out-Null
      $script:hV = [IntPtr]::Zero
      for ($i = 0; $i -lt 120; $i++) { $script:hV = VsCodeWin; if ($script:hV -ne [IntPtr]::Zero) { break }; Start-Sleep -Milliseconds 500 }
      if ($script:hV -eq [IntPtr]::Zero) { throw 'VSCODE_WINDOW_NOT_FOUND' }
      Start-Sleep -Milliseconds 2500
      Log ('VSC_LAUNCH pid-window=' + $script:hV + ' ' + (FitClient $script:hV $script:BOXX $script:BOXY $script:HALF $script:BOXH) + ' TITLE=' + [Win]::TitleOf($script:hV) + ' T=' + (Now))
    } elseif ($verb -eq 'vshow') {
      if (-not $script:hV -or $script:hV -eq [IntPtr]::Zero) { $script:hV = VsCodeWin }
      [void][Win]::ShowWindow($script:hV, 9)
      Start-Sleep -Milliseconds 300
      Log ('VSHOW=' + (FitClient $script:hV $script:BOXX $script:BOXY $script:HALF $script:BOXH) + ' T=' + (Now))
    } elseif ($verb -eq 'vhide') {
      if (-not $script:hV -or $script:hV -eq [IntPtr]::Zero) { $script:hV = VsCodeWin }
      [void][Win]::ShowWindow($script:hV, 0)
      [void][Win]::ForceForeground($script:hA)
      Start-Sleep -Milliseconds 300
      Log ('VHIDE T=' + (Now))
    } elseif ($verb -eq 'vtext') {
      if (-not $script:hV -or $script:hV -eq [IntPtr]::Zero) { $script:hV = VsCodeWin }
      [void][Win]::ForceForeground($script:hV); Start-Sleep -Milliseconds 350
      $text = [string]$st[1]; $d = 35
      if ($st.Count -gt 2) { $d = [int]$st[2] }
      [Keys2]::TypeKeys($text, $d); Start-Sleep -Milliseconds 300
      Log ('VTEXT=' + $text + ' T=' + (Now))
    } elseif ($verb -eq 'vkey') {
      if (-not $script:hV -or $script:hV -eq [IntPtr]::Zero) { $script:hV = VsCodeWin }
      [void][Win]::ForceForeground($script:hV); Start-Sleep -Milliseconds 300
      $k = [string]$st[1]
      if ($k -eq 'ctrl+s') { [Keys2]::Ctrl(0x53, 0x1F, 120) }
      elseif ($k -eq 'ctrl+n') { [Keys2]::Ctrl(0x4E, 0x31, 120) }
      elseif ($k -eq 'ctrl+g') { [Keys2]::Ctrl(0x47, 0x22, 120) }
      elseif ($k -eq 'ctrl+a') { [Keys2]::Ctrl(0x41, 0x1E, 120) }
      elseif ($k -eq 'ctrl+shift+p') { [Keys2]::CtrlShift(0x50, 0x19, 400) }
      elseif ($k -eq 'ctrl+p') { [Keys2]::Ctrl(0x50, 0x19, 200) }
      elseif ($k -eq 'ctrl+h') { [Keys2]::Ctrl(0x48, 0x23, 250) }
      elseif ($k -eq 'ctrl+end') { [Keys2]::Ctrl(0x23, 0x4F, 120) }
      elseif ($k -eq 'ctrl+alt+enter') { [Keys2]::CtrlAlt(0x0D, 0x1C, 300) }
      elseif ($k -eq 'enter') { [Keys2]::Vk(0x0D, 0x1C, 150) }
      elseif ($k -eq 'esc') { [Keys2]::Vk(0x1B, 0x01, 150) }
      elseif ($k -eq 'home') { [Keys2]::Vk(0x24, 0x47, 80) }
      elseif ($k -eq 'left') { [Keys2]::Vk(0x25, 0x4B, 45) }
      elseif ($k -eq 'shift+end') { [Keys2]::ShiftVk(0x23, 0x4F, 120) }
      elseif ($k -eq 'shift+home') { [Keys2]::ShiftVk(0x24, 0x47, 120) }
      elseif ($k -eq 'right') { [Keys2]::Vk(0x27, 0x4D, 45) }
      elseif ($k -like 'right:*') { $n = [int]($k.Split(':')[1]); for ($i = 0; $i -lt $n; $i++) { [Keys2]::Vk(0x27, 0x4D, 35) } }
      elseif ($k -like 'left:*') { $n = [int]($k.Split(':')[1]); for ($i = 0; $i -lt $n; $i++) { [Keys2]::Vk(0x25, 0x4B, 35) } }
      elseif ($k -eq 'ctrl+w') { [Keys2]::Ctrl(0x57, 0x11, 200) }
      elseif ($k -eq 'end') { [Keys2]::Vk(0x23, 0x4F, 80) }
      elseif ($k -eq 'down') { [Keys2]::Vk(0x28, 0x50, 80) }
      elseif ($k -eq 'up') { [Keys2]::Vk(0x26, 0x48, 80) }
      elseif ($k -eq 'tab') { [Keys2]::Vk(0x09, 0x0F, 80) }
      elseif ($k -like 'shift+right:*') { $n = [int]($k.Split(':')[1]); for ($i = 0; $i -lt $n; $i++) { [Keys2]::ShiftVk(0x27, 0x4D, 45) } }
      elseif ($k -like 'shift+left:*') { $n = [int]($k.Split(':')[1]); for ($i = 0; $i -lt $n; $i++) { [Keys2]::ShiftVk(0x25, 0x4B, 45) } }
      else { Log ('VKEY_UNKNOWN=' + $k) }
      Start-Sleep -Milliseconds 250
      Log ('VKEY=' + $k + ' T=' + (Now))
    } elseif ($verb -eq 'vclick') {
      [W2]::Click([int]$st[1], [int]$st[2]); Start-Sleep -Milliseconds 300
      Log ('VCLICK=' + $st[1] + ',' + $st[2] + ' T=' + (Now))
    } elseif ($verb -eq 'mkfile') {
      New-Item -ItemType File -Force ([string]$st[1]) | Out-Null
      Log ('MKFILE=' + $st[1] + ' T=' + (Now))
    } elseif ($verb -eq 'runpy') {
      RunPy ([string]$st[1])
      Log ('RUNPY_DONE T=' + (Now))
    } elseif ($verb -eq 'startapi') {
      StartApiHidden
      Log ('STARTAPI_DONE T=' + (Now))
    } elseif ($verb -eq 'prep') {
      Log ('PREP_RETIRED=' + [string]$st[1])
    } elseif ($verb -eq 'resize') {
      $h = WinOf ([string]$st[1]); $x = [int]$st[2]; $w = [int]$st[3]
      $ht = $script:BOXH
      if ($st.Count -gt 4) { $ht = [int]$st[4] }
      Log ('RESIZE=' + $st[1] + ' ' + (FitClient $h $x $script:BOXY $w $ht) + ' T=' + (Now))
    } elseif ($verb -eq 'launchB') {
      $pB = Start-Process $mintty -ArgumentList @('--title','L3-B','--size','100,38','-e',$runnerCmd) -PassThru -ErrorAction Stop
      $hB = [IntPtr]::Zero
      for ($i = 0; $i -lt 40; $i++) { $hB = [Win]::ByClassAndTitle('mintty','L3-B'); if ($hB -ne [IntPtr]::Zero) { break }; Start-Sleep -Milliseconds 250 }
      if ($hB -eq [IntPtr]::Zero) { throw 'WINDOW_B_NOT_FOUND' }
      Start-Sleep -Milliseconds 900
      $script:hB = $hB
      Log ('B_FIT=' + (FitClient $hB ($script:BOXX + $script:HALF) $script:BOXY $script:HALF $script:BOXH) + ' T=' + (Now))
    } elseif ($verb -eq 'kill8000') {
      Kill8000
    } elseif ($verb -eq 'hold') {
      Start-Sleep -Milliseconds ([int]$st[1])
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
  $script:beatRows += ("| {0} | {1} | {2} |" -f $b.id, $startAt, (($b.steps | ForEach-Object { $_ -join ' ' }) -join ' ; '))
  Log ('BEAT_END=' + $b.id + ' AT=' + (Now))
}
Start-Sleep -Seconds 1

# hard state check: the commands really ran, independent of what the screen shows
foreach ($pth in @('C:\course\03\scripts\orders_api.py','C:\course\03\scripts\check_api.py','C:\course\03\logs\order_1007.txt','C:\course\03\scripts\get_order.sh','C:\course\03\scripts\get_all.sh','C:\course\03\data\order_1007.json','C:\course\03\data\orders.json','C:\course\03\logs\wrong.txt','C:\course\03\data\order_9999.json')) {
  if (Test-Path -LiteralPath $pth) {
    $fi = Get-Item -LiteralPath $pth
    $first = ''
    try { $first = (Get-Content -LiteralPath $pth -TotalCount 1) } catch { }
    Log ('STATE=' + $pth + ' BYTES=' + $fi.Length + ' FIRST=' + $first)
  } else { Log ('STATE=' + $pth + ' MISSING') }
}

for ($i = 0; $i -lt 3; $i++) { try { $rec.StandardInput.WriteLine('q'); $rec.StandardInput.Flush() } catch {}; if ($rec.WaitForExit(15000)) { break } }
if (-not $rec.HasExited) { try { $rec.Kill() } catch {}; Start-Sleep -Seconds 2 }
$mkvLen = 0
if (Test-Path $mkv) { $mkvLen = (Get-Item $mkv).Length }
Log ("REC_EXITED=" + $rec.HasExited + " MKV_BYTES=" + $mkvLen)
if ($mkvLen -lt 10000) { throw 'RECORDER_EMPTY' }

$take = Join-Path $OutDir ($Mode + '.mp4')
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

foreach ($mk in @(@{ n='t3'; at=3 }, @{ n='t15'; at=15 }, @{ n='last'; at=[math]::Round($dur - 1.5, 1) })) {
  $at = [double]$mk.at
  if ($at -ge ($dur - 0.2)) { $at = [math]::Max(1.0, [math]::Round($dur - 0.6, 1)) }
  & $ffmpeg -hide_banner -loglevel error -y -ss $at -i $take -frames:v 1 -update 1 (Join-Path $OutDir ('L3-' + $mk.n + '.png')) 2>&1 | ForEach-Object { Log ("FRAME_ERR=" + $_) }
  Log ('FRAME=' + $mk.n + ' AT=' + $at)
}

try { Stop-Transcript | Out-Null } catch { }
git config user.name capture-bot
git config user.email capture-bot@users.noreply.github.com
$addList = @($take, $bf, $sf, $script:runLog, $script:logFile) + @(Get-ChildItem $OutDir -Filter 'L3-*.png' | Select-Object -ExpandProperty FullName)
git add -f @addList
if ($LASTEXITCODE -eq 0) {
  git commit -m ("l3 capture " + $Mode + " run " + $env:GITHUB_RUN_ID) | Out-Null
  $pushed = $false
  $takeBr = "take-" + $env:GITHUB_RUN_ID
  for ($i = 1; $i -le 6; $i++) {
    git push origin ("HEAD:refs/heads/" + $takeBr) 2>&1 | Out-Null
    if ($LASTEXITCODE -eq 0) { $pushed = $true; break }
    Start-Sleep -Seconds (Get-Random -Minimum 3 -Maximum 10)
  }
  if (-not $pushed) { throw "push to $takeBr never landed" }
  Log ('GIT_PUSH=take-' + $env:GITHUB_RUN_ID)
}
Log 'L3-CAPTURE-DONE'
