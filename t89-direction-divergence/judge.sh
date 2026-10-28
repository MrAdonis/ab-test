#!/usr/bin/env bash
# 匿名化后逐张独立盲评
set -euo pipefail
T="/Users/edon/Projects/personal/ab-test/t89-direction-divergence"
J=/tmp/brand-judge; rm -rf $J; mkdir -p $J
: > "$T/outputs/judge-map.txt"
find "$T/outputs" -maxdepth 1 -type d -name '[AB]-S*' | sort | while read d; do
  id=$(basename "$d"); h=$(echo "$id-salt89" | shasum | cut -c1-10)
  cp "$d/score.png" "$J/$h.png"; echo "$h $id" >> "$T/outputs/judge-map.txt"
done
brief_dev="开发者工具 Tally，命令行日志分析，开源 Rust 单二进制，用户是后端/运维工程师"
brief_bak="上海弄堂社区面包店麦垛，天然酵种，每周面包订阅，客人是附近住户和上班族"
while read h id; do
  case "$id" in *S1*) B="$brief_dev";; *) B="$brief_bak";; esac
  sed "s|{IMG}|$J/$h.png|; s|{BRIEF}|$B|" "$T/judge-prompt.md" > "$J/$h.prompt"
done < "$T/outputs/judge-map.txt"
cut -d' ' -f1 "$T/outputs/judge-map.txt" | xargs -P 6 -I{} sh -c \
  "cd $J && claude -p --model sonnet --permission-mode bypassPermissions --add-dir $J --output-format text < $J/{}.prompt > $J/{}.out 2>&1 || true"
while read h id; do echo "$id $(grep -o '{.*}' $J/$h.out | tail -1)"; done < "$T/outputs/judge-map.txt" | sort > "$T/outputs/judge-results.txt"
cat "$T/outputs/judge-results.txt"
