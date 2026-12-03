#!/bin/sh
cd "$(dirname "$0")"
./cyc2 < data/jobs_ext1.txt > data/ext_1.txt; echo "ext1 done $(date +%T)" >> data/run.log
./invclass 18 18 > data/invclass18.txt; echo "inv18 done $(date +%T)" >> data/run.log
