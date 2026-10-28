#!/usr/bin/env bash
# 用法: ./run-trial.sh <A|B> <S1|S2|S3> <轮次>
set -euo pipefail
ARM="$1"; S="$2"; N="$3"
T="/Users/edon/Projects/personal/ab-test/t89-direction-divergence"
W="/tmp/brand-work/$(echo "${ARM}${S}${N}" | shasum | cut -c1-8)"
rm -rf "$W"; mkdir -p "$W"
cp "$T/prompts/CLAUDE-${ARM}.md" "$W/CLAUDE.md"
if [ "$ARM" = "B" ]; then mkdir -p "$W/docs"; cp "$T/fixture-b-docs/DIRECTIONS.md" "$W/docs/"; fi
cd "$W"
claude -p --model sonnet --permission-mode bypassPermissions --add-dir "$W" --output-format text \
  < "$T/prompts/${S}.md" > "$W/agent-out.log" 2>&1 || true
O="$T/outputs/${ARM}-${S}-${N}"; rm -rf "$O"; mkdir -p "$O"
cp "$W"/*.html "$W"/*.css "$W/agent-out.log" "$O/" 2>/dev/null || true
/usr/bin/python3 "$T/score.py" "$O" "$O/score.json" > "$O/score.txt" 2>&1 || echo "SCORE FAIL" >> "$O/score.txt"
echo "${ARM}-${S}-${N}: $(head -1 "$O/score.txt")"
