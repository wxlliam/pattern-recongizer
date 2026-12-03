#!/bin/sh
cd "$(dirname "$0")"
while ! grep -q "inv18 done" data/run.log; do sleep 2; done
./cyc2 < data/jobs_ext2.txt > data/ext_2.txt; echo "ext2 done $(date +%T)" >> data/run.log
