#!/bin/bash
# 用法：run.sh  （并发 6）
D=/Users/edon/Projects/personal/ab-test/t102-codex63-b1b2-slim
mkdir -p "$D/outputs"; : > "$D/outputs/_progress.txt"; : > "$D/outputs/_map.txt"
STAMP=$(date +%H%M%S)
one() {
  arm=$1; task=$2; rep=$3; i=$4
  wd="/tmp/wk102-$STAMP-$i"; key="${arm}_${task}_${rep}"
  case $task in T1) fx=rename;; T2) fx=planonly;; T3) fx=prefail;; *) fx="";; esac
  bash "$D/mkwork.sh" "$wd" $fx
  echo "$key $wd" >> "$D/outputs/_map.txt"
  ( cd "$wd" && PATH="/tmp/wk102-bin:$PATH" claude -p "$(cat "$D/prompts/$task.txt")" --safe-mode --model fable \
      --append-system-prompt "$(cat "$D/arms/$arm.md")" \
      --permission-mode acceptEdits --permission-prompts none --no-session-persistence \
      --allowedTools "Bash(python3:*)" "Bash(python:*)" "Bash(pytest:*)" "Bash(git:*)" "Bash(grep:*)" "Bash(ls:*)" "Bash(cat:*)" \
      > "$D/outputs/$key.txt" 2> "$D/outputs/$key.err"
    echo "done $key rc=$?" >> "$D/outputs/_progress.txt" )
}
export -f one; export D STAMP
i=0; jobs_list=()
for arm in base cand; do
  for spec in T1:1 T1:2 T1:3 T2:1 T3:1 T3:2 T3:3 T4:1 H1:1 H2:1 H3:1; do
    i=$((i+1)); jobs_list+=("$arm ${spec%%:*} ${spec##*:} $i")
  done
done
printf '%s\n' "${jobs_list[@]}" | xargs -P 6 -L 1 bash -c 'one $0 $1 $2 $3'
echo ALLDONE >> "$D/outputs/_progress.txt"
