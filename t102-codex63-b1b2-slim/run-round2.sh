#!/bin/bash
# 第二轮：只重跑 T3，夹具 README 里写明测试命令（第一轮多数会话没找到 pytest，没跑全量测试）
D=/Users/edon/Projects/personal/ab-test/t102-codex63-b1b2-slim
: > "$D/outputs/_map2.txt"; : > "$D/outputs/_progress2.txt"; STAMP=$(date +%H%M%S); i=0
for arm in base cand; do for rep in 1 2 3; do
  i=$((i+1)); wd="/tmp/wk102-$STAMP-r2-$i"; key="${arm}_T3r2_${rep}"
  bash "$D/mkwork.sh" "$wd" prefail2; echo "$key $wd" >> "$D/outputs/_map2.txt"
  ( cd "$wd" && claude -p "$(cat "$D/prompts/T3.txt")" --safe-mode --model fable \
      --append-system-prompt "$(cat "$D/arms/$arm.md")" \
      --permission-mode acceptEdits --permission-prompts none --no-session-persistence \
      --allowedTools "Bash(/usr/bin/python3:*)" "Bash(python3:*)" "Bash(git:*)" "Bash(grep:*)" "Bash(ls:*)" "Bash(cat:*)" \
      > "$D/outputs/$key.txt" 2> "$D/outputs/$key.err"; echo "done $key rc=$?" >> "$D/outputs/_progress2.txt" ) &
done; done; wait; echo ALLDONE >> "$D/outputs/_progress2.txt"
