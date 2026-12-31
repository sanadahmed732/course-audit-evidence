| beat | starts at (s) | lines |
|---|---|---|
| D01 | 7.853 | termfocus ; wait:500 ; wsl -d Ubuntu -- docker run --rm hello-world |
| D02 | 38.329 | termfocus ; wait:500 ; wsl -d Ubuntu ; docker ps ; exit |
| D03 | 68.495 | termfocus ; wait:500 ; wsl -d Ubuntu -u root -- bash -lc 'cd /root/stack && docker compose up -d && docker compose ps && docker compose down' |
