#!/usr/bin/env bash
# 24 个 run，每批 6 个并行（同一轮次内两臂、多场景交错），跑完打印汇总表。
T="$(cd "$(dirname "$0")" && pwd)"
for n in 1 2 3; do
  for pair in "s1 s2 s3" "s4"; do
    for s in $pair; do
      for a in A B; do
        bash "$T/run.sh" "$s" "$a" "$n" &
      done
    done
    wait
  done
done
python3 "$T/grade.py" --all
