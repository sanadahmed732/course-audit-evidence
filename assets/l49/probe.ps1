$ErrorActionPreference='Continue'
$o=[ordered]@{}
$o['ps_cd']   = ((& 'C:\Program Files\Git\bin\bash.exe' -lc 'cd /c/course/49/daily-job && pwd' ) 2>&1) -join ' '
$o['gitver']  = ((& 'C:\Program Files\Git\bin\bash.exe' -lc 'cd /c/course/49/daily-job && git rev-parse --git-dir; git status --porcelain | head -3' ) 2>&1) -join ' '
$o['cam']     = ((& 'C:\Program Files\Git\bin\bash.exe' -lc 'cd /c/course/49/daily-job && python ../camera_box.py 1' ) 2>&1) -join ' '
$o['camrc']   = $LASTEXITCODE
$o['ls']      = ((& 'C:\Program Files\Git\bin\bash.exe' -lc 'ls -la /c/course/49/daily-job | head -8' ) 2>&1) -join ' '
$p = Join-Path $env:GITHUB_WORKSPACE 'out/L1-REHEARSAL-timing.jsonl'
($o | ConvertTo-Json -Compress) | Set-Content -Encoding utf8 $p
exit 3
