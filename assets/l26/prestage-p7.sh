#!/bin/bash
# prestage-p7.sh - the state page 26-P08 of lecture 26 starts from: everything part one left behind
# (prestage-p2), which already holds mart.fact_sales, so the page only builds snow and draws it.
set -u
ASSETS='/d/a/course-audit-evidence/course-audit-evidence/assets/l26'
bash "$ASSETS/prestage-p2.sh" || exit 1
EDGE='/c/Program Files (x86)/Microsoft/Edge/Application/msedge.exe'
CHROME='/c/Program Files/Google/Chrome/Application/chrome.exe'
if [ -x "$EDGE" ]; then echo "BROWSER=msedge"; elif [ -x "$CHROME" ]; then echo "BROWSER=chrome"; else echo "BROWSER=MISSING"; exit 1; fi
echo "PRESTAGE-P7 ready"
