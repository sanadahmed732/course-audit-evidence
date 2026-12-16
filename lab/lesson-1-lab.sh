#!/usr/bin/env bash
# lesson-1-lab.sh — المحاضرة الأولى
# Shell: Git Bash on Windows. No PowerShell commands anywhere in this file.
set -u
if [ "${1:-}" = "editor-check" ]; then
  printf '\n=== S06R (new shell)\n'
  printf '\n### CMD: command -v code\n'; command -v code; printf '### EXIT: %s\n' "$?"
  printf '\n### CMD: code --version\n'; code --version; printf '### EXIT: %s\n' "$?"
  printf '\n### CMD: echo "$PATH" | tr ":" "\\n" | grep -i code\n'; printf "%s\n" "$PATH" | tr ':' '\n' | grep -i -e code -e 'Microsoft VS'; printf '### EXIT: %s\n' "$?"
  exit 0
fi
say() { printf '\n=== %s\n' "$*"; }
run() { printf '\n### CMD: %s\n' "$*"; bash -c "$*" 2>&1; printf '### EXIT: %s\n' "$?"; }

say S01   # نسخة الشل والمكان
run 'bash --version | head -n 1'
run 'uname -s -r -m'
run 'pwd'

say S02   # بايثون: هل النظام بيشوفه
run 'which python'
run 'python --version'
run 'which py'
run 'py --version'

say S03   # جيت
run 'which git'
run 'git --version'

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
run 'echo "$PATH"'
run 'printf "%s\n" "$PATH" | tr ":" "\n"'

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
run 'cd data-engineering-course && pwd && python hello.py'
run 'cd data-engineering-course && echo "exit=$?"'

say S15   # الامتداد المخفي
run 'cd data-engineering-course/01-foundations && printf "print(1)\n" > hello2.py.txt && ls -1'

say S16   # العربي على الشاشة
run 'cd data-engineering-course/01-foundations && python hello.py'

say DONE
