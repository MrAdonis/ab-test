#!/usr/bin/env bash
# 用法: heldout/run.sh <h1|h2|h3> <x|y>   x = 无规则，y = CLAUDE.md 带 variants/C-rule-v2.md
# 产出落 outputs/heldout/<task><arm>/（h2 保留整个工作目录）
set -uo pipefail
H="$(cd "$(dirname "$0")" && pwd)"; T="$(dirname "$H")"
TASK="$1"; ARM="$2"
O="$T/outputs/heldout/$TASK$ARM"; [ -s "$O/reply.md" ] && { echo "skip $TASK$ARM"; exit 0; }
rm -rf "$O"; mkdir -p "$O"
W="/tmp/site-run/scratch-$(openssl rand -hex 3)"; mkdir -p "$W"
printf '# scratch\n\n随手写东西的目录。\n' > "$W/CLAUDE.md"
[ "$ARM" = y ] && cat "$T/variants/C-rule-v2.md" >> "$W/CLAUDE.md"
(cd "$W" && claude -p --model fable --setting-sources project --permission-mode bypassPermissions \
  < "$H/$TASK.txt" > "$O/reply.md" 2> "$O/err.log") || true
rm -f "$W/CLAUDE.md"; rsync -a --exclude __pycache__ --exclude .pytest_cache "$W/" "$O/work/"
echo "done $TASK$ARM $(wc -c < "$O/reply.md")"
