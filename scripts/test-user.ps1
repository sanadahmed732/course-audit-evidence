$ErrorActionPreference='Continue'
$outDir = Join-Path $PWD 'out'
New-Item -ItemType Directory -Force $outDir | Out-Null
Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Drawing
function Shot($p){ $b=[System.Windows.Forms.SystemInformation]::VirtualScreen; $bmp=New-Object System.Drawing.Bitmap $b.Width,$b.Height; $g=[System.Drawing.Graphics]::FromImage($bmp); $g.CopyFromScreen($b.Left,$b.Top,0,0,$bmp.Size); $bmp.Save($p,[System.Drawing.Imaging.ImageFormat]::Png); $g.Dispose(); $bmp.Dispose() }
Write-Host ("session=" + (Get-Process -Id $PID).SessionId)
Write-Host ("whoami=" + (whoami))
Write-Host ("host=" + $env:COMPUTERNAME)
(& net accounts) 2>&1 | Write-Host
$user='student'; $pass='Student2026Course!'
try {
  $sec0 = ConvertTo-SecureString $pass -AsPlainText -Force
  $null = New-LocalUser -Name $user -Password $sec0 -PasswordNeverExpires -ErrorAction Stop
  Write-Host "newlocaluser=ok"
  Add-LocalGroupMember -Group 'Users' -Member $user -ErrorAction SilentlyContinue
  Write-Host "added-to-users"
} catch { Write-Host ("create-error=" + $_.Exception.Message) }
Write-Host ("exists=" + [bool](Get-LocalUser -Name $user -ErrorAction SilentlyContinue))
$git='C:\Program Files\Git\usr\bin\mintty.exe'
$sec = ConvertTo-SecureString $pass -AsPlainText -Force
$cred = New-Object System.Management.Automation.PSCredential($user,$sec)
$p=$null
try {
  $p = Start-Process $git -ArgumentList '--title','STUDENTTEST','-i','/usr/bin/bash','-l','-c','whoami; echo HELLO-FROM-STUDENT; sleep 45' -Credential $cred -LoadUserProfile -PassThru
  Write-Host ("pid=" + $p.Id)
} catch { Write-Host ("launch-error=" + $_.Exception.Message) }
Start-Sleep -Seconds 12
Shot (Join-Path $outDir 'user-test-1.png')
foreach($pr in (Get-Process mintty -ErrorAction SilentlyContinue)){ Write-Host ("mintty pid=" + $pr.Id + " session=" + $pr.SessionId + " title=[" + $pr.MainWindowTitle + "] hwnd=" + $pr.MainWindowHandle) }
Start-Sleep -Seconds 3
Shot (Join-Path $outDir 'user-test-2.png')
