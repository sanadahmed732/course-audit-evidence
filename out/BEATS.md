| beat | starts at (s) | lines |
|---|---|---|
| a_cd | 7.085 | cd 02 @800 |
| p09_a | 16.433 | cp /c/course/stage/count_cancelled_guarded.sh scripts/count_cancelled.sh @6000 |
| p09_b | 32.899 | cat scripts/count_cancelled.sh @6000 |
| p09_c | 48.077 | bash scripts/count_cancelled.sh data/wrong.csv @6000 |
| p09_d | 63.784 | echo $? @6000 |
| p09_e | 78.242 | bash scripts/count_cancelled.sh data/orders_2014-11-28.csv @6000 |
| p09_f | 94.326 | bash scripts/count_cancelled.sh data/orders_2014-11-28.csv @6000 |
| p09_g | 110.347 | bash scripts/count_cancelled.sh data/orders_2014-11-28.csv @6000 |
