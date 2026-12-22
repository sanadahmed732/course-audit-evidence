param(
  [string]$Clips = 'L1-REHEARSAL',
  [string]$OutDir = 'out',
  [int]$ClientW = 1680,
  [int]$ClientH = 640,
  [int]$FontPx = 28,
  [string]$Face = 'Cascadia Mono',
  [int]$TopMargin = 16
)
# Anchors the rehearsal workflow patches before it runs, held inside a literal
# here-string so the patch edits text only and defines nothing.
$anchors = @'
  Seed-L1 $cid
  $takeCommands = $prefix + $takeCommands
  $defs['L1-A'] =
  if ($cid -eq 'L1-A') {
  $script:recTarget = 'hwnd=' + $h
  -WorkingDirectory $repoDir -PassThru
  Join-Path $HOME 'data-engineering-course'
'@
$Id = 'L1-REHEARSAL'
$ErrorActionPreference = 'Stop'
New-Item -ItemType Directory -Force $OutDir | Out-Null
$script:logFile = Join-Path $OutDir ("capture-" + $env:GITHUB_RUN_ID + ".log")
if (Test-Path $script:logFile) { Remove-Item $script:logFile -Force }
function Log([string]$m) {
  $line = (Get-Date).ToString('HH:mm:ss') + ' ' + $m
  Write-Host $line
  Add-Content -LiteralPath $script:logFile -Value $line -Encoding UTF8
}
function LogRaw([string]$m) {
  Write-Host $m
  Add-Content -LiteralPath $script:logFile -Value $m -Encoding UTF8
}
# ---------------- ffmpeg ----------------
$ffmpeg = $null
$c = Get-Command ffmpeg -ErrorAction SilentlyContinue
if ($c) { $ffmpeg = $c.Source }
if (-not $ffmpeg) { $ffmpeg = Get-ChildItem 'C:\ProgramData\chocolatey\lib' -Filter ffmpeg.exe -Recurse -ErrorAction SilentlyContinue | Select-Object -First 1 -ExpandProperty FullName }
if (-not $ffmpeg) { throw 'FFMPEG_MISSING' }
Log ("FFMPEG=" + $ffmpeg)

# ---------------- display ----------------
Add-Type -AssemblyName System.Windows.Forms
$scr = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds
LogRaw ("SCREEN=" + $scr.Width + "x" + $scr.Height)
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
Log ("PIN=" + $ver + " DIR=" + $target)

# ---------------- stage C:\course ----------------
$proj = 'C:\course'
New-Item -ItemType Directory -Force (Join-Path $proj '01-foundations') | Out-Null
$u = New-Object System.Text.UTF8Encoding($false)
[System.IO.File]::WriteAllText((Join-Path $proj '01-foundations\hello.py'), "print('hello from a python file')`n", $u)
Log 'STAGE=C:\course with 01-foundations\hello.py'

# ---------------- git bash ----------------
$bash = 'C:\Program Files\Git\bin\bash.exe'
if (-not (Test-Path $bash)) { throw 'BASH_MISSING' }
Log ("BASH=" + $bash)
$rc = "PS1='\[\e[1;32m\]\w\[\e[0m\] \$ '`ncd /c/course`n"
[System.IO.File]::WriteAllText((Join-Path $proj '.rc'), $rc, $u)
Log ("RC=" + ($rc -replace "`n", ' | '))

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
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECT r);
  [DllImport("user32.dll")] public static extern bool GetClientRect(IntPtr h, out RECT r);
  [DllImport("user32.dll")] public static extern bool ClientToScreen(IntPtr h, ref POINT p);
  [DllImport("user32.dll")] public static extern IntPtr FindWindow(string cls, string name);
  [StructLayout(LayoutKind.Sequential)] public struct RECT { public int Left, Top, Right, Bottom; }
  [StructLayout(LayoutKind.Sequential)] public struct POINT { public int X, Y; }
  public static string TitleOf(IntPtr h) { StringBuilder t = new StringBuilder(256); GetWindowText(h, t, 256); return t.ToString(); }
  public static IntPtr FindByPid(int pid) {
    IntPtr found = IntPtr.Zero;
    EnumWindows(delegate(IntPtr h, IntPtr l) {
      uint p; GetWindowThreadProcessId(h, out p);
      if ((int)p != pid) return true;
      if (!IsWindowVisible(h)) return true;
      StringBuilder c = new StringBuilder(256); GetClassName(h, c, 256);
      if (c.ToString() != "ConsoleWindowClass") return true;
      found = h; return false;
    }, IntPtr.Zero);
    return found;
  }
  public static List<IntPtr> ConsoleWindows() {
    List<IntPtr> res = new List<IntPtr>();
    EnumWindows(delegate(IntPtr h, IntPtr l) {
      if (!IsWindowVisible(h)) return true;
      StringBuilder c = new StringBuilder(256); GetClassName(h, c, 256);
      if (c.ToString() == "ConsoleWindowClass") res.Add(h);
      return true;
    }, IntPtr.Zero);
    return res;
  }
  public static int HideAllExcept(IntPtr keep) {
    int n = 0;
    EnumWindows(delegate(IntPtr h, IntPtr l) {
      if (h == keep) return true;
      if (!IsWindowVisible(h)) return true;
      StringBuilder c = new StringBuilder(256); GetClassName(h, c, 256);
      string cls = c.ToString();
      if (cls == "Progman" || cls == "WorkerW" || cls == "Shell_TrayWnd" || cls == "Shell_SecondaryTrayWnd") { ShowWindow(h, 0); n++; return true; }
      return true;
    }, IntPtr.Zero);
    return n;
  }
}
'@

# ---------------- console look: legacy conhost, 28 px Consolas, no scrollbar ----------------
try {
  New-Item -Path 'HKCU:\Console\%%Startup' -Force | Out-Null
  Set-ItemProperty 'HKCU:\Console\%%Startup' -Name 'DelegationConsole' -Value '{B23D10C0-E52E-411E-9D5B-C09FDF709C7D}' -Force
  Set-ItemProperty 'HKCU:\Console\%%Startup' -Name 'DelegationTerminal' -Value '{B23D10C0-E52E-411E-9D5B-C09FDF709C7D}' -Force
  Log 'DELEG=conhost'
} catch { Log ('DELEG_FAIL=' + $_.Exception.Message) }
foreach ($k in @('HKCU:\Console', 'HKCU:\Console\powershell.exe', 'HKCU:\Console\bash.exe')) {
  New-Item -Path $k -Force | Out-Null
  Set-ItemProperty $k -Name FaceName -Value 'Consolas'
  Set-ItemProperty $k -Name FontFamily -Value 54 -Type DWord
  Set-ItemProperty $k -Name FontSize -Value 0x001C0000 -Type DWord
  Set-ItemProperty $k -Name FontWeight -Value 400 -Type DWord
  Set-ItemProperty $k -Name ScreenBufferSize -Value 0x001F0080 -Type DWord
  Set-ItemProperty $k -Name ColorTable00 -Value 0x00000000 -Type DWord
  Set-ItemProperty $k -Name ColorTable07 -Value 0x00C0C0C0 -Type DWord
  Set-ItemProperty $k -Name ScreenColors -Value 0x00000007 -Type DWord
  Set-ItemProperty $k -Name QuickEdit -Value 0 -Type DWord
}
Log 'CONSOLE_LOOK=Consolas 28px buffer 128x31 (no scrollbar)'

# ---------------- console input child (types without needing window focus) ----------------
$typePs = Join-Path $env:RUNNER_TEMP 'console-type.ps1'
@'
param([int]$TargetPid,[string]$Text,[string]$Out)
$ErrorActionPreference = 'Stop'
Add-Type -TypeDefinition @"
using System; using System.Runtime.InteropServices;
public class Cin {
  [DllImport("kernel32.dll", SetLastError=true)] public static extern bool FreeConsole();
  [DllImport("kernel32.dll", SetLastError=true)] public static extern bool AttachConsole(uint pid);
  [DllImport("kernel32.dll", SetLastError=true, CharSet=CharSet.Unicode)] public static extern IntPtr CreateFileW(string n, uint a, uint s, IntPtr sec, uint d, uint f, IntPtr t);
  [StructLayout(LayoutKind.Sequential, CharSet=CharSet.Unicode)] public struct KEY_EVENT_RECORD { public int bKeyDown; public ushort wRepeatCount; public ushort wVirtualKeyCode; public ushort wVirtualScanCode; public char UnicodeChar; public uint dwControlKeyState; }
  [StructLayout(LayoutKind.Explicit, CharSet=CharSet.Unicode)] public struct INPUT_RECORD { [FieldOffset(0)] public ushort EventType; [FieldOffset(4)] public KEY_EVENT_RECORD KeyEvent; }
  [DllImport("kernel32.dll", SetLastError=true, CharSet=CharSet.Unicode)] public static extern bool WriteConsoleInputW(IntPtr h, INPUT_RECORD[] r, uint n, out uint w);
  public static int Send(IntPtr h, string text, bool enter) {
    foreach (char c in text) {
      INPUT_RECORD[] a = new INPUT_RECORD[2];
      a[0].EventType = 1; a[1].EventType = 1;
      a[0].KeyEvent.bKeyDown = 1; a[1].KeyEvent.bKeyDown = 0;
      a[0].KeyEvent.wRepeatCount = 1; a[1].KeyEvent.wRepeatCount = 1;
      a[0].KeyEvent.UnicodeChar = c; a[1].KeyEvent.UnicodeChar = c;
      uint w; if (!WriteConsoleInputW(h, a, 2, out w)) return 0;
      System.Threading.Thread.Sleep(16);
    }
    if (enter) {
      INPUT_RECORD[] a = new INPUT_RECORD[2];
      a[0].EventType = 1; a[1].EventType = 1;
      a[0].KeyEvent.bKeyDown = 1; a[1].KeyEvent.bKeyDown = 0;
      a[0].KeyEvent.wRepeatCount = 1; a[1].KeyEvent.wRepeatCount = 1;
      a[0].KeyEvent.wVirtualKeyCode = 13; a[1].KeyEvent.wVirtualKeyCode = 13;
      a[0].KeyEvent.UnicodeChar = '\r'; a[1].KeyEvent.UnicodeChar = '\r';
      uint w; if (!WriteConsoleInputW(h, a, 2, out w)) return 0;
    }
    return 1;
  }
}
"@
[void][Cin]::FreeConsole()
if (-not [Cin]::AttachConsole([uint32]$TargetPid)) { [IO.File]::WriteAllText($Out, 'ATTACH_FAILED'); exit 1 }
$h = [Cin]::CreateFileW('CONIN$', [uint32]3221225472, [uint32]3, [IntPtr]::Zero, [uint32]3, [uint32]0, [IntPtr]::Zero)
$hv = [int64]$h
if ($hv -eq 0 -or $hv -eq -1) { [IO.File]::WriteAllText($Out, 'CONIN_FAILED'); exit 1 }
$h = [IntPtr]$hv
$ok = [Cin]::Send($h, $Text, $true)
[IO.File]::WriteAllText($Out, ('SENT=' + $ok))
'@ | Set-Content -LiteralPath $typePs -Encoding UTF8
Log ('TYPE_HELPER=' + $typePs)


$env:PATH = "$target;" + $env:PATH
$env:TERM = 'xterm-256color'
$stamp = Join-Path $env:RUNNER_TEMP ("bash-hwnd-" + [guid]::NewGuid().ToString('N') + '.txt')
$bootstrap = @'
$ErrorActionPreference = 'Stop'
Add-Type -TypeDefinition 'using System; using System.Runtime.InteropServices; public class OwnCon { [DllImport("kernel32.dll")] public static extern IntPtr GetConsoleWindow(); }'
$h = [OwnCon]::GetConsoleWindow()
if ($h -eq [IntPtr]::Zero) { throw 'BOOTSTRAP_NO_CONSOLE' }
$Host.UI.RawUI.WindowTitle = 'GITBASH-CAPTURE'
[System.IO.File]::WriteAllText('__STAMP__', ([string]$PID + '|' + $h.ToInt64()))
& 'C:\Program Files\Git\bin\bash.exe' --rcfile /c/course/.rc -i
'@
$bootstrap = $bootstrap.Replace('__STAMP__', $stamp.Replace("'", "''"))
$encoded = [Convert]::ToBase64String([Text.Encoding]::Unicode.GetBytes($bootstrap))
$shell = Join-Path $env:SystemRoot 'System32\WindowsPowerShell\v1.0\powershell.exe'
$p = Start-Process $shell -ArgumentList @('-NoLogo','-NoProfile','-NoExit','-EncodedCommand',$encoded) -WorkingDirectory $proj -PassThru -ErrorAction Stop
Log ("CONSOLE_PID=" + $p.Id)
$hwnd = [IntPtr]::Zero
$conPid = 0
for ($i = 0; $i -lt 80; $i++) {
  if ($p.HasExited) { throw ("CONSOLE_HOST_EXITED: " + $p.ExitCode) }
  if (Test-Path -LiteralPath $stamp) {
    $raw = [System.IO.File]::ReadAllText($stamp)
    if ($raw -match '^(\d+)\|(\d+)$') {
      $conPid = [int]$Matches[1]
      $h = [IntPtr][int64]$Matches[2]
      if ($h -ne [IntPtr]::Zero) { $hwnd = $h; break }
    }
  }
  Start-Sleep -Milliseconds 250
}
if ($hwnd -eq [IntPtr]::Zero) {
  $titles = @([Win]::ConsoleWindows() | ForEach-Object { [Win]::TitleOf($_) })
  Log ("CONSOLE_WINDOWS=" + (($titles | Where-Object { $_ }) -join ' ; '))
  throw 'BASH_WINDOW_NOT_FOUND'
}
Log ("CONSOLE_HWND=" + $hwnd + " HOST_PID=" + $conPid + " TITLE=" + [Win]::TitleOf($hwnd))
Start-Sleep -Seconds 4



# ---------------- place the console full screen ----------------
[void][Win]::SetWindowPos($hwnd, [IntPtr]::Zero, 0, 0, 1920, 1080, 0x0004 -bor 0x0010)
Start-Sleep -Milliseconds 1200
$wr = New-Object 'Win+RECT'; $cr = New-Object 'Win+RECT'
$gotW = [Win]::GetWindowRect($hwnd, [ref]$wr)
$gotC = [Win]::GetClientRect($hwnd, [ref]$cr)
$cw = $cr.Right - $cr.Left; $ch = $cr.Bottom - $cr.Top
$pt = New-Object 'Win+POINT'; $pt.X = 0; $pt.Y = 0
$gotO = [Win]::ClientToScreen($hwnd, [ref]$pt)
Log ("WINDOW_RECT_OK=" + $gotW + " CLIENT_RECT_OK=" + $gotC + " ORIGIN_OK=" + $gotO + " CLIENT=" + $cw + "x" + $ch + " ORIGIN=" + $pt.X + "," + $pt.Y)
if ($cw -le 0 -or $ch -le 0) { $cw = 1920; $ch = 1080; $pt.X = 0; $pt.Y = 0; Log 'CLIENT_RECT_UNREADABLE=using full screen as the text area' }


# ---------------- typing ----------------
Add-Type -ErrorAction Stop -TypeDefinition @'
using System;
using System.ComponentModel;
using System.Runtime.InteropServices;
using System.Threading;
public class Keys {
  [StructLayout(LayoutKind.Sequential)] public struct KEYBDINPUT { public ushort Vk, Scan; public uint Flags, Time; public UIntPtr ExtraInfo; }
  [StructLayout(LayoutKind.Explicit, Size=40)] public struct INPUT {
    [FieldOffset(0)] public uint Type;
    [FieldOffset(8)] public KEYBDINPUT Key;
  }
  [DllImport("user32.dll", SetLastError=true)] static extern uint SendInput(uint n, INPUT[] records, int cb);
  [DllImport("user32.dll")] static extern IntPtr GetForegroundWindow();
  [DllImport("user32.dll")] static extern bool SetCursorPos(int x, int y);
  [DllImport("user32.dll")] static extern void mouse_event(uint f, uint dx, uint dy, uint d, UIntPtr e);
  public static void Click(int x, int y) {
    SetCursorPos(x, y);
    System.Threading.Thread.Sleep(120);
    mouse_event(0x0002, 0, 0, 0, UIntPtr.Zero);
    System.Threading.Thread.Sleep(60);
    mouse_event(0x0004, 0, 0, 0, UIntPtr.Zero);
  }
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

$script:recStart = $null
$script:timings = @()
function Type-Line([string]$t, [int]$d = 30) {
  $out = Join-Path $env:RUNNER_TEMP ("type-" + [guid]::NewGuid().ToString('N') + '.txt')
  & (Join-Path $env:SystemRoot 'System32\WindowsPowerShell\v1.0\powershell.exe') -NoProfile -ExecutionPolicy Bypass -File $typePs -TargetPid $conPid -Text $t -Out $out | Out-Null
  $res = ''
  if (Test-Path $out) { $res = [IO.File]::ReadAllText($out) }
  if ($res -ne 'SENT=1') { throw ('CONSOLE_INPUT_FAILED: ' + $res) }
  $el = [math]::Round(((Get-Date) - $script:recStart).TotalSeconds, 3)
  $script:timings += [pscustomobject]@{ at = $el; cmd = $t }
  Log ("TYPED=" + $t + " T=" + $el)
  Start-Sleep -Milliseconds 1400
}

# ---------------- record ----------------
[void][Win]::HideAllExcept($hwnd)
[void][Win]::SetForegroundWindow($hwnd)
Start-Sleep -Milliseconds 800
$mkv = Join-Path $OutDir ($Id + '-raw.mkv')
if (Test-Path $mkv) { Remove-Item $mkv -Force }
$psi = New-Object System.Diagnostics.ProcessStartInfo
$psi.FileName = $ffmpeg
$psi.Arguments = "-hide_banner -y -f gdigrab -framerate 30 -i desktop -pix_fmt yuv420p -c:v libx264 -preset veryfast -crf 20 `"$mkv`""
$psi.UseShellExecute = $false
$psi.RedirectStandardInput = $true
$psi.RedirectStandardError = $false
$psi.RedirectStandardOutput = $false
$script:recStart = Get-Date
$rec = [System.Diagnostics.Process]::Start($psi)
Start-Sleep -Seconds 3
if ($rec.HasExited) { throw ("RECORDER_EARLY_EXIT: " + $rec.ExitCode) }
Log 'REC=started'

Type-Line 'cd /c/course' 26
Type-Line 'ls' 26
Type-Line 'cd 01-foundations' 24
Type-Line 'python --version' 26
Type-Line 'python hello.py' 26
Start-Sleep -Seconds 3

for ($i = 0; $i -lt 3; $i++) {
  try { $rec.StandardInput.WriteLine('q'); $rec.StandardInput.Flush() } catch {}
  if ($rec.WaitForExit(15000)) { break }
}
if (-not $rec.HasExited) { try { $rec.Kill() } catch {}; Start-Sleep -Seconds 2 }
$mkvLen = 0
if (Test-Path $mkv) { $mkvLen = (Get-Item $mkv).Length }
Log ("REC_EXITED=" + $rec.HasExited + " MKV_BYTES=" + $mkvLen)
if ($mkvLen -lt 10000) { throw 'RECORDER_EMPTY' }

$take = Join-Path $OutDir ($Id + '.mp4')
& $ffmpeg -hide_banner -loglevel error -y -i $mkv -c copy -movflags +faststart $take 2>&1 | ForEach-Object { Log ("REMUX=" + $_) }
if (-not (Test-Path $take)) { throw 'TAKE_MISSING' }
Log ("TAKE=" + $take + " BYTES=" + (Get-Item $take).Length)

# ---------------- frames: full desktop, then cropped to the client box ----------------
$lastAt = ($script:timings | Measure-Object -Property at -Maximum).Maximum
$dur = [double](& ffprobe -v error -show_entries format=duration -of csv=p=0 $take)
$mid = [math]::Round(($script:timings[1].at + 2.0), 1)
$marks = @(
  @{ name = 't3';  at = 3 },
  @{ name = 't15'; at = $mid },
  @{ name = 't30'; at = [math]::Round(($lastAt + 2.0), 1) }
)
$cropW = [int][math]::Min($cw, $ClientW); if ($cropW % 2) { $cropW-- }
$cropH = [int][math]::Min($ch - $TopMargin, $ClientH - $TopMargin); if ($cropH % 2) { $cropH-- }
$vf = "crop=$cropW`:$cropH`:$($pt.X)`:$($pt.Y),pad=$($ClientW)`:$($ClientH)`":0:$TopMargin`:black"
Log ("CROP_FILTER=" + $vf + " TAKE_SECONDS=" + $dur)
$timingOut = Join-Path $OutDir ($Id + '-timing.jsonl')
if (Test-Path $timingOut) { Remove-Item $timingOut -Force }
foreach ($t in $script:timings) { ('{{"at":{0},"cmd":{1}}}' -f $t.at, ($t.cmd | ConvertTo-Json -Compress)) | Add-Content -LiteralPath $timingOut -Encoding UTF8 }
foreach ($mk in $marks) {
  $at = [double]$mk.at
  if ($at -ge ($dur - 0.2)) { $at = [math]::Max(1.0, [math]::Round($dur - 0.6, 1)) }
  $raw = Join-Path $OutDir ("{0}-{1}-raw.png" -f $Id, $mk.name)
  $fin = Join-Path $OutDir ("{0}-{1}.png" -f $Id, $mk.name)
  & $ffmpeg -hide_banner -loglevel error -y -ss $at -i $take -frames:v 1 -update 1 $raw 2>&1 | ForEach-Object { Log ("FRAME_ERR=" + $_) }
  & $ffmpeg -hide_banner -loglevel error -y -i $raw -vf $vf -frames:v 1 -update 1 $fin 2>&1 | ForEach-Object { Log ("CROP_ERR=" + $_) }
  if (-not (Test-Path $fin)) { throw ("FRAME_MISSING: " + $fin) }
  $dims = (& $ffmpeg -hide_banner -i $fin 2>&1 | Select-String 'Video:').Line
  Log ("FRAME=" + $mk.name + " AT=" + $at + " FILE=" + $fin + " " + $dims.Trim())
}
# ---------------- verdict ----------------
$probe = & ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0 $take
$status = @()
$status += "BASH-CAPTURE: harness ran"
$status += "screen=$($scr.Width)x$($scr.Height)"
$status += "console=conhost Consolas 28px buffer 128x31 window 1920x1080"
$status += "client=$($cw)x$($ch) target=$ClientW x $ClientH"
$status += "client_origin=$($pt.X),$($pt.Y) take=$($probe)"
$status += "python=$ver"
$status += "typed=$($script:timings.Count) lines"
[IO.File]::WriteAllText((Join-Path $OutDir ("bash-capture-" + $env:GITHUB_RUN_ID + ".txt")), ($status -join "`r`n") + "`r`n", [Text.UTF8Encoding]::new($false))
Log (($status -join ' | '))
Log 'BASH-CAPTURE-DONE'
