$ErrorActionPreference = 'SilentlyContinue'
try {
  if (-not ([System.Management.Automation.PSTypeName]'ConFont').Type) {
    Add-Type -TypeDefinition @'
using System;
using System.Runtime.InteropServices;
public class ConFont {
  [StructLayout(LayoutKind.Sequential)] public struct COORD { public short X; public short Y; }
  [StructLayout(LayoutKind.Sequential, CharSet=CharSet.Unicode)] public struct FONTEX {
    public uint cbSize; public uint nFont; public COORD dwFontSize; public uint FontFamily;
    public uint FontWeight; public uint Italic; public uint Underline; public uint StrikeOut;
    public uint CharSet; [MarshalAs(UnmanagedType.ByValTStr, SizeConst=32)] public string FaceName;
  }
  [DllImport("kernel32.dll", SetLastError=true)] public static extern IntPtr GetStdHandle(int n);
  [DllImport("kernel32.dll", SetLastError=true)] public static extern bool SetCurrentConsoleFontEx(IntPtr h, bool max, ref FONTEX f);
  [DllImport("kernel32.dll", SetLastError=true)] public static extern bool SetConsoleScreenBufferSize(IntPtr h, COORD c);
}
'@
  }
  $h = [ConFont]::GetStdHandle(-11)
  $f = New-Object ConFont+FONTEX
  $f.cbSize = [uint32]84
  $f.nFont = 0
  $f.dwFontSize.X = 0
  $f.dwFontSize.Y = 26
  $f.FontFamily = 54
  $f.FontWeight = 400
  $f.FaceName = 'Consolas'
  $ok = [ConFont]::SetCurrentConsoleFontEx($h, $false, [ref]$f)
  Write-Host ("BIGFONT=" + $ok)
} catch { Write-Host ("BIGFONT_FAIL=" + $_.Exception.Message) }
