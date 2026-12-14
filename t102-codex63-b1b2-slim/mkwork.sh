#!/bin/bash
# 建一个工作目录。用法：mkwork.sh <目标目录> [夹具名]
# 给了夹具名就拷进去并建一个初始提交；没给就是空目录。
set -eu
D=$(cd "$(dirname "$0")" && pwd)
wd="$1"; fx="${2:-}"
mkdir -p "$wd"
if [ -n "$fx" ]; then
  cp "$D/fixtures/$fx/"* "$wd/"
  git -C "$wd" init -q
  git -C "$wd" add -A
  git -C "$wd" -c user.email=dev@example.com -c user.name=dev commit -qm "init"
fi
