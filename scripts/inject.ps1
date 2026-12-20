param([int]$TargetPid, [string]$TextFile, [int]$DelayMs = 25, [switch]$Enter)
$src = @"
using System;
using System.Runtime.InteropServices;
public class ConIn {
  [StructLayout(LayoutKind.Explicit)]
  public struct REC { [FieldOffset(0)] public ushort EventType; [FieldOffset(4)] public KEYEV KeyEvent; }
  [StructLayout(LayoutKind.Sequential, CharSet=CharSet.Unicode)]
  public struct KEYEV { public int bKeyDown; public ushort wRepeatCount; public ushort wVirtualKeyCode; public ushort wVirtualScanCode; public char UnicodeChar; public uint dwControlKeyState; }
  [DllImport("kernel32.dll", SetLastError=true)] public static extern bool FreeConsole();
  [DllImport("kernel32.dll", SetLastError=true)] public static extern bool AttachConsole(uint pid);
  [DllImport("kernel32.dll", SetLastError=true)] public static extern IntPtr GetStdHandle(int n);
  [DllImport("kernel32.dll", SetLastError=true, CharSet=CharSet.Unicode)] public static extern IntPtr CreateFileW(string name, uint access, uint share, IntPtr sec, uint disp, uint flags, IntPtr tmpl);
  [DllImport("kernel32.dll", SetLastError=true)] public static extern bool WriteConsoleInputW(IntPtr h, REC[] b, uint len, out uint written);
  public static string Type(uint pid, string s, int delayMs) {
    FreeConsole();
    if (!AttachConsole(pid)) return "ATTACH_FAIL:" + Marshal.GetLastWin32Error();
    IntPtr h = CreateFileW("CONIN$", 0xC0000000, 3, IntPtr.Zero, 3, 0, IntPtr.Zero);
    if (h == IntPtr.Zero || h.ToInt64() == -1) { FreeConsole(); return "NO_CONIN:" + Marshal.GetLastWin32Error(); }
    int count = 0;
    foreach (char c in s) {
      REC[] r = new REC[2];
      r[0].EventType = 1; r[0].KeyEvent.bKeyDown = 1; r[0].KeyEvent.wRepeatCount = 1; r[0].KeyEvent.UnicodeChar = c;
      r[1].EventType = 1; r[1].KeyEvent.bKeyDown = 0; r[1].KeyEvent.wRepeatCount = 1; r[1].KeyEvent.UnicodeChar = c;
      uint w;
      if (!WriteConsoleInputW(h, r, 2, out w)) { FreeConsole(); return "WRITE_FAIL:" + Marshal.GetLastWin32Error() + ":at" + count; }
      count++;
      if (delayMs > 0) System.Threading.Thread.Sleep(delayMs);
    }
    FreeConsole();
    return "OK:" + count;
  }
}
"@
Add-Type -TypeDefinition $src
$text = [System.IO.File]::ReadAllText($TextFile, [System.Text.Encoding]::UTF8)
if ($Enter) { $text = $text + "`r" }
"INJECT=" + [ConIn]::Type([uint32]$TargetPid, $text, $DelayMs)
