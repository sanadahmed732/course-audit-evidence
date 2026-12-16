#!/usr/bin/env bash
# lesson-1-lab.sh — المحاضرة الأولى
# Shell: Git Bash on Windows. No PowerShell commands anywhere in this file.
# Modes:
#   pass-a   PYTHONIOENCODING=utf-8. Answers: is the file where you think it is,
#            and is the wrong-folder failure the only failure in that beat?
#   pass-b   No encoding variable. Answers: what this console does with Arabic.
#   editor-check  New process after the install: does the command appear?
set -u
mode="${1:-pass-a}"
# Run the whole lab in a clean working directory under the home folder, so the
# paths and the prompt read the way a learner's do. Same lab, tidier room.
mkdir -p "$HOME/lab" && cd "$HOME/lab"
say() { printf '\n=== %s\n' "$*"; }
run() { printf '\n### CMD: %s\n' "$*"; bash -c "$*" 2>&1; printf '### EXIT: %s\n' "$?"; }

if [ "$mode" = "editor-check" ]; then
  printf '\n\n######## EDITOR, NEW PROCESS — answers: the installer ran, so why is the command still missing?\n'
  printf '\n### CMD: ls "/c/Users/runneradmin/AppData/Local/Programs/Microsoft VS Code/bin"\n'
  ls "/c/Users/runneradmin/AppData/Local/Programs/Microsoft VS Code/bin" 2>&1
  printf '### EXIT: %s\n' "$?"
  printf '\n### CMD: command -v code\n'; command -v code 2>&1; printf '### EXIT: %s\n' "$?"
  printf '\n### CMD: code --version\n'; code --version 2>&1; printf '### EXIT: %s\n' "$?"
  printf '\n### CMD: echo "$PATH" | tr ":" "\\n" | grep -i "VS Code"\n'
  printf '%s\n' "$PATH" | tr ':' '\n' | grep -i "VS Code" 2>&1; printf '### EXIT: %s\n' "$?"
  printf '\n### CMD: export PATH="$PATH:/c/Users/runneradmin/AppData/Local/Programs/Microsoft VS Code/bin" && command -v code\n'
  export PATH="$PATH:/c/Users/runneradmin/AppData/Local/Programs/Microsoft VS Code/bin"
  command -v code 2>&1; printf '### EXIT: %s\n' "$?"
  printf '\n### CMD: code --version\n'; code --version 2>&1; printf '### EXIT: %s\n' "$?"
  exit 0
fi

if [ "$mode" = "pass-a" ]; then
  export PYTHONIOENCODING=utf-8
  printf '\n\n######## PASS A — PYTHONIOENCODING=utf-8 — answers: where the file is, and what the wrong folder really costs\n'
else
  printf '\n\n######## PASS B — no encoding variable — answers: what this console does with the Arabic line\n'
fi

say S01   # نسخة الشل والمكان
run 'bash --version | head -n 1'
run 'uname -s -r -m'
run 'pwd'

say S02   # بايثون: هل النظام بيشوفه، وأي واحد
run 'which python'
run 'python --version'
run 'which py'
run 'py --version'

say S03   # جيت
run 'which git'
run 'git --version'

if [ "$mode" = "pass-a" ]; then
say S04   # المحرر قبل التثبيت
run 'command -v code'
run 'code --version'

say S05   # تثبيت المحرر على الجهاز ده
run 'winget --version'
run 'winget install --id Microsoft.VisualStudioCode -e --source winget --accept-package-agreements --accept-source-agreements --silent'

say S06   # نفس الشل، بعد التثبيت
run 'command -v code'
run 'code --version'

say S07   # مدير تثبيت بايثون، لو موجود على الجهاز ده
run 'command -v pymanager'
run 'pymanager list --online 3.14 | head -n 20'

say S08   # اللستة اللي النظام بيدوّر فيها
run 'echo "$PATH" | tr ":" "\n" | grep -c .'
run 'echo "$PATH" | tr ":" "\n" | grep -i "VS Code"'
fi

say S09   # شجرة المشروع
run 'mkdir -p data-engineering-course/00-notes data-engineering-course/01-foundations data-engineering-course/02-python data-engineering-course/03-sql data-engineering-course/04-projects data-engineering-course/99-scratch'
run 'cd data-engineering-course && ls -1'

say S10   # ريد مي في الجذر
run 'cd data-engineering-course && printf "# data-engineering-course\n\nمشروع الكورس: كل ملف وله فولدر يخصه.\n" > README.md && cat README.md'

say S11   # ملف بايثون سطر واحد
run 'cd data-engineering-course && printf "print(\"أهلاً من بايثون\")\nprint(\"hello from python\")\n" > 01-foundations/hello.py && ls -l 01-foundations'

say S12   # انت واقف فين
run 'cd data-engineering-course && pwd'
run 'cd data-engineering-course && cd 01-foundations && pwd'

say S13   # نفس الأمر من المكان الصح
run 'cd data-engineering-course/01-foundations && python hello.py'

say S14   # نفس الأمر من المكان الغلط
run 'cd data-engineering-course && pwd && python hello.py; echo "exit=$?"'

say S15   # الامتداد المخفي
run 'cd data-engineering-course/01-foundations && printf "print(1)\n" > hello2.py.txt && ls -1'

say S16   # العربي على الشاشة
run 'cd data-engineering-course/01-foundations && python hello.py'

say DONE
