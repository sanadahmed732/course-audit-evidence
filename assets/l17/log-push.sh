#!/usr/bin/env bash
# Push the harness's own log to the branch every two minutes, from a detached loop, so a slow or
# stalled capture is visible while it is still running (the harness only pushes at the end).
R='/d/a/course-audit-evidence/course-audit-evidence'
BR="$1"
cat > /c/log-push-loop.sh <<EOF
#!/usr/bin/env bash
cd $R || exit 0
for i in \$(seq 1 60); do
  sleep 120
  git add -f out/*.log out/pg-prestage.log 2>/dev/null
  git -c user.name=capture-bot -c user.email=capture-bot@users.noreply.github.com commit -qm "log heartbeat \$i" 2>/dev/null
  git push -q origin HEAD:refs/heads/$BR 2>/dev/null
done
EOF
chmod +x /c/log-push-loop.sh
nohup bash /c/log-push-loop.sh > /c/log-push.out 2>&1 &
echo "LOG-PUSH started for $BR pid=$!"
