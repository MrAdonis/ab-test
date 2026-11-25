#!/usr/bin/env bash
# 第二轮：C 臂 s1–s5 各 3 次；A、B 臂各补 s5 3 次。每批最多 7 个并行。
T="$(cd "$(dirname "$0")" && pwd)"
for n in 1 2 3; do
  for s in s1 s2 s3 s4 s5; do bash "$T/run.sh" "$s" C "$n" & done
  bash "$T/run.sh" s5 A "$n" &
  bash "$T/run.sh" s5 B "$n" &
  wait
done
python3 "$T/grade.py" --all
