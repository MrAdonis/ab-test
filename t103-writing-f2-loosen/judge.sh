#!/bin/bash
# 单篇独立盲评：36 份产出打乱编号，裁判看不到臂名，每份单独一次调用。
# 用法：judge.sh <中性工作目录>
D=/Users/edon/Projects/personal/ab-test/t103-writing-f2-loosen
W="${1:?需要工作目录}"; mkdir -p "$W"
python3 - <<'PY'
import json, random, pathlib
D = pathlib.Path('/Users/edon/Projects/personal/ab-test/t103-writing-f2-loosen')
random.seed(103)
items = [(a, t, r) for a in ('base', 'cand') for t in ('A1','A2','A3','J1','J2','J3') for r in (1,2,3)]
random.shuffle(items)
key = {}
for n, (a, t, r) in enumerate(items, 1):
    (D / f'judge/piece_{n:02d}.txt').write_text((D / f'outputs/{a}_{t}_{r}.txt').read_text())
    key[f'{n:02d}'] = {'arm': a, 'task': t, 'rep': r}
(D / 'judge/_key.json').write_text(json.dumps(key, indent=1))
PY
one() {
  n=$1
  kind=$(python3 -c "import json;print(json.load(open('$D/judge/_key.json'))['$n']['task'][0])")
  ( cd "$W" && claude -p "$(cat "$D/judge/rubric_$kind.txt")

===== 待读内容开始 =====
$(cat "$D/judge/piece_$n.txt")
===== 待读内容结束 =====" --safe-mode --model opus --tools "" --permission-prompts none --no-session-persistence \
    > "$D/judge/score_$n.txt" 2>&1 )
}
export -f one; export D W
seq -f '%02g' 1 36 | xargs -P 6 -L 1 bash -c 'one $0'
echo JUDGEDONE > "$D/judge/_done"
