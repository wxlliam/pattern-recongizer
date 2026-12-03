#!/bin/sh
cd "$(dirname "$0")"
for t in c3t v3 v3c4 c4 c4c4; do ./cyc2 < data/jobs_$t.txt > data/raw_$t.txt; echo "$t done $(date +%T)" >> data/run.log; done
