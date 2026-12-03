#!/bin/sh
# runs the whole discovery census on one core
cd "$(dirname "$0")"
for T in P R A Q I P44 C; do
  ./census < data/jobs_$T.txt > data/raw_$T.txt.tmp && mv data/raw_$T.txt.tmp data/raw_$T.txt
  date > data/done_$T
done
