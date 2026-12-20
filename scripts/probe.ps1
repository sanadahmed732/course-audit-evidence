param([string]$Tag = 'x')
$outDir = Join-Path $PWD.Path 'out'
New-Item -ItemType Directory -Force $outDir | Out-Null
"TAG=$Tag"
$os = Get-CimInstance Win32_OperatingSystem
"OS=" + $os.Caption + " build " + $os.BuildNumber
"ARCH=$env:PROCESSOR_ARCHITECTURE"
"SESSION=" + (Get-Process -Id $PID).SessionId
"EXPLORER=" + [bool](Get-Process explorer -ErrorAction SilentlyContinue)
Add-Type -AssemblyName System.Windows.Forms, System.Drawing
$b = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds
"SCREEN=$($b.Width)x$($b.Height)"
$bmp = New-Object System.Drawing.Bitmap $b.Width, $b.Height
$gg = [System.Drawing.Graphics]::FromImage($bmp)
$gg.CopyFromScreen($b.Location, [System.Drawing.Point]::Empty, $b.Size)
$gg.Dispose()
$png = Join-Path $outDir ("probe-$Tag.png")
$bmp.Save($png, [System.Drawing.Imaging.ImageFormat]::Png)
$bmp.Dispose()
"PNG_BYTES=" + (Get-Item $png).Length
try { "APPX_LIST=" + (Get-AppxPackage -ErrorAction Stop | Measure-Object).Count } catch { "APPX_LIST_FAIL=" + $_.Exception.Message }
"APPXSVC=" + (Get-Service AppXSvc -ErrorAction SilentlyContinue).Status
try { $msix = Join-Path $env:TEMP 'pymanager.msix'
  Invoke-WebRequest 'https://www.python.org/ftp/python/pymanager/python-manager-26.5.msix' -OutFile $msix
  "MSIX_BYTES=" + (Get-Item $msix).Length
  try { Add-AppxPackage -Path $msix -ErrorAction Stop; "APPX_INSTALL=OK" } catch { "APPX_INSTALL_FAIL=" + $_.Exception.Message }
  try { "PYMGR=" + ((Get-AppxPackage -Name '*PythonInstallManager*' -ErrorAction Stop | Select-Object -First 1).Version) } catch { "PYMGR_FAIL=" + $_.Exception.Message }
} catch { "MSIX_DOWNLOAD_FAIL=" + $_.Exception.Message }
try { "WINGET=" + (((winget --version) 2>&1) | Out-String).Trim() } catch { "WINGET_FAIL" }
