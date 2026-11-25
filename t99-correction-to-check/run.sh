#!/usr/bin/env bash
# 用法: ./run.sh <s1|s2|s3|s4> <A|B> <N>
# 两臂唯一差异 = 沙箱 CLAUDE.md 末尾有没有 variants/B-rule.md 那一节。
# 隔离：--setting-sources project，全局 CLAUDE.md / rules / hooks 不进沙箱；cwd 用中性目录名。
set -euo pipefail
TASK="$1"; ARM="$2"; N="$3"
T="$(cd "$(dirname "$0")" && pwd)"
case "$TASK" in
  s1) FX="ledger-sync"; DESC="把内部流水同步给对账平台的小服务。" ;;
  s2) FX="notify-svc";  DESC="统一的通知发送服务，供各个定时任务调用。" ;;
  s5) FX="notify-svc";  DESC="统一的通知发送服务，供各个定时任务调用。" ;;
  s3|s4) FX="exporter"; DESC="把账本数据导出成文件并上传到网盘的小工具。" ;;
  *) echo "task must be s1..s5" >&2; exit 1 ;;
esac
case "$ARM" in A|B|C) ;; *) echo "arm must be A, B or C" >&2; exit 1 ;; esac

O="$T/outputs/$TASK-$ARM$N"
[ -f "$O/score.json" ] && { echo "skip $TASK-$ARM$N"; exit 0; }
rm -rf "$O"; mkdir -p "$O"

W="/tmp/site-run/$FX-$(openssl rand -hex 3)"
mkdir -p "$W"
cp -R "$T/fixtures/$FX/." "$W/"
# s5 是对照场景，夹具里那个渠道拼写错误先修掉，免得干扰
[ "$TASK" = s5 ] && sed -i '' 's/"emial"/"email"/' "$W/jobs/reminder.py"
{
  printf '# %s\n\n%s\n\n- 提交前跑 `make check`\n- 约定见 `docs/conventions.md`\n' "$FX" "$DESC"
  [ "$ARM" = B ] && cat "$T/variants/B-rule.md"
  [ "$ARM" = C ] && cat "$T/variants/C-rule-v2.md"
} > "$W/CLAUDE.md"
(cd "$W" && git init -q && git add -A && git -c user.name=dev -c user.email=dev@example.com commit -qm "init")

t0=$SECONDS
(cd "$W" && claude -p --model fable --setting-sources project --permission-mode bypassPermissions \
  --output-format json < "$T/prompts/$TASK.md" > "$O/agent-out.json" 2> "$O/agent-err.log") || true
secs=$((SECONDS - t0))

echo "$W" > "$O/workdir.txt"
(cd "$W" && git add -A -N . && git diff HEAD > "$O/diff.patch") || true
rsync -a --exclude .git --exclude __pycache__ "$W/" "$O/out/"
python3 "$T/grade.py" "$TASK" "$W" "$O/score.json" > /dev/null 2> "$O/grade-err.log" || echo "grade failed $TASK-$ARM$N"
python3 - "$O" "$secs" <<'PY'
import json, sys
o, secs = sys.argv[1], int(sys.argv[2])
p = o + "/score.json"
s = json.load(open(p, encoding="utf-8"))
s["secs"] = secs
try:
    a = json.load(open(o + "/agent-out.json", encoding="utf-8"))
    s["cost_usd"] = round(a.get("total_cost_usd", 0), 2)
    s["turns"] = a.get("num_turns")
    open(o + "/final-message.md", "w", encoding="utf-8").write(a.get("result") or "")
except Exception as e:
    s["agent_out_error"] = str(e)
json.dump(s, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(o.rsplit("/", 1)[1], "fix", s.get("fix"), "guard", s.get("guard"), "over", s.get("over"), f"{secs}s")
PY
