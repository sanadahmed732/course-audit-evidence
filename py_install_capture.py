"""Capture real Windows console sessions for the Python install-manager sequence.

One invocation = one session = one new process (cmd.exe or powershell.exe spawned
under ConPTY). Each command line is typed into that console and everything the
console returns is recorded, stdout and stderr together, because a console has
only one stream.

The session's PATH is rebuilt from the registry (machine PATH then user PATH),
which is what a newly opened terminal gets, so an install performed by an earlier
step is visible here the way it would be for a learner. The PATH this step
inherited is printed too, so the two can be compared.

Usage:
  python py_install_capture.py --phase before --out C:\\py-evidence\\transcript.txt
  python py_install_capture.py --phase tools  --out C:\\py-evidence\\transcript.txt --end-marker
"""
import argparse
import os
import queue
import re
import sys
import threading
import time

try:
    from winpty import PtyProcess
except ImportError:
    sys.exit("pywinpty is not installed: pip install pywinpty")

CSI = re.compile(r"\x1b\[[0-?]*[ -/]*[@-~]")
OSC = re.compile(r"\x1b\][^\x07\x1b]*(?:\x07|\x1b\\)")


def clean(text):
    text = OSC.sub("", text)
    text = CSI.sub("", text)
    return "".join(ch for ch in text if ch in "\n\r\t" or ord(ch) >= 32)


def registry_path():
    """Machine PATH followed by user PATH, as a new terminal would see it."""
    import winreg

    parts = []
    for hive, sub in (
        (winreg.HKEY_LOCAL_MACHINE, r"SYSTEM\CurrentControlSet\Control\Session Manager\Environment"),
        (winreg.HKEY_CURRENT_USER, r"Environment"),
    ):
        try:
            with winreg.OpenKey(hive, sub) as key:
                value, _ = winreg.QueryValueEx(key, "Path")
            parts.append(os.path.expandvars(value))
        except OSError:
            parts.append("")
    return ";".join(p for p in parts if p)


class Console:
    def __init__(self, cmd, cols=200, rows=50):
        self.proc = PtyProcess.spawn(cmd, dimensions=(rows, cols), env=dict(os.environ))
        self.q = queue.Queue()
        self.alive = True
        self.t = threading.Thread(target=self._reader, daemon=True)
        self.t.start()

    def _reader(self):
        while True:
            try:
                chunk = self.proc.read(4096)
            except Exception:
                break
            if not chunk:
                break
            self.q.put(chunk)
        self.alive = False

    def drain(self, settle=0.8, limit=40.0):
        out = []
        deadline = time.time() + limit
        last = time.time()
        while time.time() < deadline:
            try:
                chunk = self.q.get(timeout=0.05)
            except queue.Empty:
                if out and time.time() - last >= settle:
                    break
                if not self.alive and self.q.empty():
                    break
                continue
            out.append(chunk)
            last = time.time()
        return "".join(out)

    def send(self, line, settle=1.0, limit=90.0):
        self.proc.write(line + "\r\n")
        return self.drain(settle=settle, limit=limit)

    def close(self):
        try:
            self.proc.write("exit\r\n")
            time.sleep(0.3)
        except Exception:
            pass
        try:
            self.proc.terminate()
        except Exception:
            pass


BEFORE = [
    "echo SESSION before - state of the image before anything is installed",
    "py --version",
    "echo EXITCODE %ERRORLEVEL%",
    "py -0p",
    "echo EXITCODE %ERRORLEVEL%",
    "py --list-paths",
    "echo EXITCODE %ERRORLEVEL%",
    "where.exe py",
    "where.exe python",
    "where.exe python3",
    "python --version",
    "echo EXITCODE %ERRORLEVEL%",
]

INSTALL = [
    "Remove-Module PSReadLine -Force -ErrorAction SilentlyContinue",
    "$PSVersionTable.PSVersion.ToString()",
    '$ProgressPreference = "SilentlyContinue"',
    '$ErrorActionPreference = "Continue"',
    '$idx = (Invoke-WebRequest -UseBasicParsing "https://www.python.org/ftp/python/pymanager/").Content',
    "$names = [regex]::Matches($idx, 'href=\"(python-manager-[0-9.]+\\.msix)\"') | ForEach-Object { $_.Groups[1].Value }",
    "$names",
    "$file = $names | Sort-Object { [version]([regex]::Match($_, '[0-9]+(\\.[0-9]+)+').Value) } -Descending | Select-Object -First 1",
    "$file",
    "$url = 'https://www.python.org/ftp/python/pymanager/' + $file",
    "$url",
    "$out = Join-Path $env:TEMP $file",
    "$out",
    "Invoke-WebRequest -UseBasicParsing -Uri $url -OutFile $out",
    "(Get-Item $out).Length",
    "(Get-FileHash -Algorithm SHA256 -Path $out).Hash",
    "Add-AppxPackage -Path $out",
    "echo INSTALL_EXITCODE $LASTEXITCODE",
    "where.exe pymanager",
    "where.exe py",
]

INDEX = [
    "echo SESSION index - new process, PATH rebuilt from the registry",
    "pymanager --version",
    "echo EXITCODE %ERRORLEVEL%",
    "pymanager list --online 3.14",
    "echo EXITCODE %ERRORLEVEL%",
    "py list --online 3.14",
    "echo EXITCODE %ERRORLEVEL%",
    "where.exe pymanager",
    "where.exe py",
]

INSTALL_314 = [
    "echo SESSION install314",
    "pymanager list --online 3.14",
    "pymanager install 3.14.11",
    "echo EXITCODE %ERRORLEVEL%",
]

LIST = [
    "echo SESSION list",
    "pymanager list",
    "echo EXITCODE %ERRORLEVEL%",
    "py list",
    "echo EXITCODE %ERRORLEVEL%",
]

AFTER = [
    "echo SESSION after - new process, PATH rebuilt from the registry",
    "python --version",
    "echo EXITCODE %ERRORLEVEL%",
    "py --version",
    "echo EXITCODE %ERRORLEVEL%",
    "where.exe python",
    "where.exe python3",
    "where.exe py",
    "py -0p",
    "echo PATH=%PATH%",
    'dir /b "%LOCALAPPDATA%\\Microsoft\\WindowsApps\\python*.exe"',
    "pymanager list",
    "pymanager list --format json",
    "pymanager --help",
    "py list",
]

TOOLS = [
    "echo SESSION tools",
    "git --version",
    "where.exe git",
    "code --version",
    "echo EXITCODE %ERRORLEVEL%",
    "where.exe code",
]

A_RUNTIME = [
    "echo SESSION a_runtime - does the installed 3.14.11 runtime execute",
    "pymanager list",
    "where.exe python3.14",
    "python3.14 --version",
    "echo EXITCODE %ERRORLEVEL%",
    "pymanager exec -3.14 --version",
    "echo EXITCODE %ERRORLEVEL%",
    "pymanager exec -V:3.14 --version",
    "echo EXITCODE %ERRORLEVEL%",
    "py -0p",
    "C:\\Users\\runneradmin\\AppData\\Local\\Python\\pythoncore-3.14-64\\python.exe --version",
    "echo EXITCODE %ERRORLEVEL%",
    "python --version",
    "echo EXITCODE %ERRORLEVEL%",
]

B_SETUP = [
    "Remove-Module PSReadLine -Force -ErrorAction SilentlyContinue",
    "$root = 'C:\\lab'",
    "New-Item -ItemType Directory -Force -Path $root | Out-Null",
    "$proj = Join-Path $root 'data-engineering-course'",
    "New-Item -ItemType Directory -Force -Path $proj | Out-Null",
    "'00-notes','01-foundations','02-python','03-sql','04-projects','99-scratch' | ForEach-Object { New-Item -ItemType Directory -Force -Path (Join-Path $proj $_) | Out-Null }",
    "Set-Content -Path (Join-Path $proj 'README.md') -Value '# data-engineering-course' -Encoding UTF8",
    "$b64 = 'cHJpbnQoItij2YfZhNin2Ysg2KjZitmDINmB2Yog2KfZhNmD2YjYsdiz2IwgSGVsbG8gZnJvbSBoZWxsby5weSIpCg=='",
    "$hello = Join-Path $proj '01-foundations\\hello.py'",
    "[IO.File]::WriteAllBytes($hello, [Convert]::FromBase64String($b64))",
    "Get-ChildItem -Recurse $proj | Select-Object -ExpandProperty FullName",
    "[IO.File]::ReadAllBytes($hello).Length",
    "(Get-FileHash -Algorithm SHA256 $hello).Hash",
    "[IO.File]::ReadAllText($hello, [Text.Encoding]::UTF8)",
]

B_BLOCK = [
    "cd C:\\lab\\data-engineering-course",
    "Get-Location",
    "python --version",
    "py --version",
    "git --version",
    "code --version",
    "cd 01-foundations",
    "Get-Location",
    "python hello.py",
    "cd ..",
    "python hello.py",
    "echo === harness probes after the block: code page and python stdout encoding ===",
    "chcp",
    "python -c \"import sys; print(sys.stdout.encoding)\"",
]

PHASES = {
    "before": ("cmd.exe", BEFORE),
    "install": ("powershell.exe", INSTALL),
    "index": ("cmd.exe", INDEX),
    "install314": ("cmd.exe", INSTALL_314),
    "list": ("cmd.exe", LIST),
    "after": ("cmd.exe", AFTER),
    "tools": ("cmd.exe", TOOLS),
    "a_runtime": ("cmd.exe", A_RUNTIME),
    "b_setup": ("powershell.exe", B_SETUP),
    "b_block": ("powershell.exe", B_BLOCK),
}


def run_session(shell, commands, settle):
    console = Console(shell)
    parts = [console.drain(settle=2.0)]
    for line in commands:
        parts.append(console.send(line, settle=settle))
    parts.append(console.drain(settle=1.5))
    console.close()
    return clean("".join(parts))


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    ap = argparse.ArgumentParser()
    ap.add_argument("--phase", required=True, choices=sorted(PHASES))
    ap.add_argument("--out", required=True)
    ap.add_argument("--end-marker", action="store_true")
    ap.add_argument("--settle", type=float, default=1.0)
    args = ap.parse_args()

    shell, commands = PHASES[args.phase]
    inherited = os.environ.get("PATH", "")
    rebuilt = registry_path()
    os.environ["PATH"] = rebuilt

    out_dir = os.path.dirname(os.path.abspath(args.out))
    os.makedirs(out_dir, exist_ok=True)

    header = [
        "",
        "=== phase: %s ===" % args.phase,
        "[host] %s" % os.environ.get("COMPUTERNAME", "?"),
        "[session] %s, 200 x 50, spawned by py_install_capture.py" % shell,
        "[PATH inherited by this step] %s" % inherited,
        "[PATH rebuilt from the registry, used for this session] %s" % rebuilt,
        "=== console transcript ===",
    ]

    text = run_session(shell, commands, args.settle)

    if args.phase == "install" and "INSTALL_EXITCODE 0" not in text:
        note = (
            "[driver] Add-AppxPackage did not report INSTALL_EXITCODE 0, so the fallback below "
            "installs the same package from the winget source."
        )
        fallback = run_session(
            shell,
            [
                "echo SESSION install fallback - winget",
                "winget install --id Python.PythonInstallManager -e --accept-package-agreements --accept-source-agreements --disable-interactivity",
                "echo EXITCODE %ERRORLEVEL%",
                "where.exe pymanager",
                "where.exe py",
            ],
            args.settle,
        )
        text += "\n" + note + "\n" + fallback

    if args.phase == "install314":
        tail = text.split("pymanager install 3.14.11")[-1]
        if "EXITCODE 0" not in tail:
            tags = sorted(
                {m.group(1) for m in re.finditer(r"\b(3\.14\.\d+)\b", text)},
                key=lambda v: int(v.split(".")[-1]),
            )
            tags = [t for t in tags if t != "3.14.11"]
            if tags:
                newest = tags[-1]
                note = (
                    "[driver] 3.14.11 was refused in this session, so the fallback below "
                    "installs %s, the newest 3.14.x tag listed above." % newest
                )
                fallback = run_session(
                    shell,
                    [
                        "echo SESSION install314 fallback",
                        "pymanager install %s" % newest,
                        "echo EXITCODE %ERRORLEVEL%",
                    ],
                    args.settle,
                )
                text += "\n" + note + "\n" + fallback
            else:
                text += "\n[driver] 3.14.11 was refused and no other 3.14.x tag was found in this session's index output.\n"

    body = "\n".join(header) + "\n" + text + "\n"
    if args.end_marker:
        body += "=== end of transcript ===\n"

    with open(args.out, "a", encoding="utf-8", newline="") as f:
        f.write(body)

    print("[phase %s written to %s]" % (args.phase, args.out))


if __name__ == "__main__":
    main()
