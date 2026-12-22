$ErrorActionPreference = 'SilentlyContinue'
$log = Join-Path $env:TEMP 'bigfont.log'
try {
  if (-not ([System.Management.Automation.PSTypeName]'ConFont').Type) {
    Add-Type -TypeDefinition @'
using System;
using System.Runtime.InteropServices;
public class ConFont {
  [StructLayout(LayoutKind.Sequential)] public struct COORD { public short X; public short Y; }
  [StructLayout(LayoutKind.Sequential, CharSet=System.Runtime.InteropServices.CharSet.Unicode)]
  public struct FONTEX {
    public uint cbSize; public uint nFont; public COORD dwFontSize; public uint FontFamily;
    public uint FontWeight; public uint Italic; public uint Underline; public uint StrikeOut;
    public uint CharsetField;
    [MarshalAs(UnmanagedType.ByValTStr, SizeConst=32)] public string FaceName;
  }
  [DllImport("kernel32.dll", SetLastError=true)] public static extern IntPtr GetStdHandle(int n);
  [DllImport("kernel32.dll", SetLastError=true)] public static extern bool SetCurrentConsoleFontEx(IntPtr h, bool max, ref FONTEX f);
  [DllImport("kernel32.dll", SetLastError=true)] public static extern bool GetCurrentConsoleFontEx(IntPtr h, bool max, ref FONTEX f);
}
'@
  }
  $h = [ConFont]::GetStdHandle(-11)
  $f = New-Object ConFont+FONTEX
  $f.cbSize = [uint32]84
  $f.nFont = 0
  $f.dwFontSize.X = 0
  $f.dwFontSize.Y = 28
  $f.FontFamily = 54
  $f.FontWeight = 500
  $f.FaceName = 'Consolas'
  $ok = [ConFont]::SetCurrentConsoleFontEx($h, $false, [ref]$f)
  $g = New-Object ConFont+FONTEX
  $g.cbSize = [uint32]84
  $rok = [ConFont]::GetCurrentConsoleFontEx($h, $false, [ref]$g)
  ("BIGFONT=" + $ok + " WINERR=" + [System.Runtime.InteropServices.Marshal]::GetLastWin32Error() + " READ=" + $rok + " H=" + $g.dwFontSize.Y + " W=" + $g.dwFontSize.X + " FACE=" + $g.FaceName + " HANDLE=" + $h) | Set-Content -Path $log -Encoding ASCII
} catch {
  ("BIGFONT_FAIL=" + $_.Exception.Message) | Set-Content -Path $log -Encoding ASCII
  if ($_.Exception.InnerException -and $_.Exception.InnerException.Errors) {
    ($_.Exception.InnerException.Errors | ForEach-Object { "CE=" + $_.ToString() }) | Add-Content -Path $log -Encoding ASCII
  }
}
Start-Sleep -Milliseconds 600
Clear-Host
