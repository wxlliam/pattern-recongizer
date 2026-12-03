#!/bin/sh
# kill-stage extension: same job lists, larger N  (R 12, P 11, A 11, I 10, Q 10)
cd "$(dirname "$0")"
run() { sed "s/^$2 [0-9]* /$2 $3 /" data/jobs_$1.txt | ./census > data/ext_$1.txt.tmp && mv data/ext_$1.txt.tmp data/ext_$1.txt; date > data/extdone_$1; }
run R R 12
run P P 11
run A A 11
run I I 10
run Q Q 10
