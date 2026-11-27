#!/bin/bash
# t101 runner：5 篇稿 × A/B × 2 轮。对照稿（t78 公开）出 outputs/，课程稿出 private/outputs/（不入库）
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"
run_one() {
  local pdir="$1" odir="$2" task="$3" v="$4" rep="$5"
  local sb; sb=$(mktemp -d "/tmp/t101-${task}-${v}${rep}-XXXXXX")
  local prompt; prompt=$(cat "$HERE/prompts/rules-${v}.txt" "$pdir/${task}.txt")
  ( cd "$sb" && claude -p "$prompt" --model sonnet --permission-mode bypassPermissions \
      > "$odir/${task}-${v}${rep}.md" 2> "$odir/${task}-${v}${rep}.err" )
  echo "done: ${task}-${v}${rep}"
}
for rep in 1 2; do
  for v in A B; do
    for t in task1-market-analysis task2-tech-post; do run_one "$HERE/prompts" "$HERE/outputs" "$t" "$v" "$rep" & done
    for t in task3-5567-report task4-5511-proposal task5-5511-overview; do run_one "$HERE/private/prompts" "$HERE/private/outputs" "$t" "$v" "$rep" & done
  done
  wait
done
