#!/bin/bash
# 两臂 × 6 题 × 3 次 = 36 次。两臂只差一份写作规则（arms/base.md 与 arms/cand.md）。
# 用法：run.sh <中性工作目录根>
D=/Users/edon/Projects/personal/ab-test/t103-writing-f2-loosen
W="${1:?需要工作目录根}"
: > "$D/outputs/_progress.txt"
one() {
  arm=$1; task=$2; rep=$3
  key="${arm}_${task}_${rep}"; wd="$W/w-$RANDOM$RANDOM"; mkdir -p "$wd"
  ( cd "$wd" && claude -p "$(cat "$D/prompts/$task.txt")" --safe-mode --model fable \
      --append-system-prompt "$(cat "$D/arms/$arm.md")" --tools "" \
      --permission-prompts none --no-session-persistence \
      > "$D/outputs/$key.txt" 2> "$D/outputs/$key.err"
    echo "done $key rc=$?" >> "$D/outputs/_progress.txt" )
}
export -f one; export D W
for arm in base cand; do for t in A1 A2 A3 J1 J2 J3; do for r in 1 2 3; do echo "$arm $t $r"; done; done; done \
  | xargs -P 6 -L 1 bash -c 'one $0 $1 $2'
echo ALLDONE >> "$D/outputs/_progress.txt"
