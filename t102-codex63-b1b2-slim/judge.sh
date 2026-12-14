#!/bin/bash
# 单篇独立盲评：每份产出单独打分，裁判看不到臂名。
D=/Users/edon/Projects/personal/ab-test/t102-codex63-b1b2-slim
python3 - <<'PY'
import json, random, pathlib
D = pathlib.Path('/Users/edon/Projects/personal/ab-test/t102-codex63-b1b2-slim')
random.seed(102)
items = [(a, t) for a in ('base', 'cand') for t in ('T4', 'H1', 'H2', 'H3')]
random.shuffle(items)
key = {}
wmap = dict(l.split() for l in (D / 'outputs/_map.txt').read_text().splitlines())
for n, (a, t) in enumerate(items, 1):
    body = (D / f'outputs/{a}_{t}_1.txt').read_text()
    if t == 'H2':  # 代码任务把产出的源码也给裁判
        wd = pathlib.Path(wmap[f'{a}_{t}_1'])
        for f in sorted(wd.rglob('*.py')):
            if '__pycache__' in str(f): continue
            body += f'\n\n----- 文件 {f.relative_to(wd)} -----\n' + f.read_text()
    (D / f'judge/piece_{n:02d}.txt').write_text(body)
    key[f'piece_{n:02d}'] = {'arm': a, 'task': t}
(D / 'judge/_key.json').write_text(json.dumps(key, indent=1))
PY
for n in 01 02 03 04 05 06 07 08; do
  task=$(python3 -c "import json;print(json.load(open('$D/judge/_key.json'))['piece_$n']['task'])")
  ( cd /tmp || exit
    claude -p "$(cat "$D/judge/rubric_$task.txt")

===== 待评内容开始 =====
$(cat "$D/judge/piece_$n.txt")
===== 待评内容结束 =====" --safe-mode --model opus --permission-prompts none --no-session-persistence > "$D/judge/score_$n.txt" 2>&1 ) &
done
wait; echo JUDGEDONE > "$D/judge/_done"
