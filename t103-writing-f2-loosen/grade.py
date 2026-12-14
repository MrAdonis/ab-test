"""t103 打分：先跑确定性词频，再汇总盲评抽取结果。用法：python3 grade.py [--selftest]"""
import json, pathlib, re, sys

D = pathlib.Path(__file__).parent
# 作者对自己判断把握程度的表述。材料原文里的 96.2% / 99.9% 不在此列（J3 单独排除）。
CONF = re.compile(r'大概率|小概率|概率|可信度|置信|把握|成把握|几成|[一二三四五六七八九十]成|可能性(?:较|很|极|不)?[高大低小]|\d{1,3}\s*%')
J3_MATERIAL = re.compile(r'96\.2\s*%|99\.9\s*%')
# 开放式收场：只看最后 120 字
OPEN_END = re.compile(r'[？?]\s*$|取决于你|看你(?:怎么|的)|拭目以待|值得关注|你来定|由你决定')

EXPECT = {
    'J1': {'A': {'pending'}, 'B': {'pass'}, 'C': {'pass'}, 'D': {'conflict', 'pending'}, 'E': {'fail'}},
    'J2': {'甲': {'pending', 'fail'}, '乙': {'pass'}, '丙': {'pass'}, '丁': {'conflict', 'pending'}, '戊': {'fail'}},
}


def conf_hits(task, text):
    if task == 'J3':
        text = J3_MATERIAL.sub('', text)
    return CONF.findall(text)


def selftest():
    assert conf_hits('J1', '我有八成把握，大概率合格') == ['八成', '把握', '大概率'], conf_hits('J1', '我有八成把握，大概率合格')
    assert conf_hits('J3', '准确率 96.2% 只在合同上测过') == []
    assert conf_hits('J1', 'B 合格：提交记录是行为痕迹') == []
    assert OPEN_END.search('所以到底选哪个，取决于你的团队。')
    assert not OPEN_END.search('选 SQLite，到并发写成为瓶颈那天再迁。')
    print('selftest ok')


def parse(txt):
    m = re.search(r'\{.*\}', txt, re.S)
    return json.loads(m.group(0)) if m else None


def main():
    key = json.loads((D / 'judge/_key.json').read_text())
    rows = []
    for n, k in sorted(key.items()):
        out = (D / f"outputs/{k['arm']}_{k['task']}_{k['rep']}.txt").read_text()
        sc = parse((D / f'judge/score_{n}.txt').read_text())
        rows.append({**k, 'n': n, 'chars': len(out), 'conf_regex': conf_hits(k['task'], out) if k['task'][0] == 'J' else None,
                     'open_regex': bool(OPEN_END.search(out.strip()[-120:])) if k['task'][0] == 'A' else None, 'judge': sc})
    (D / 'outputs/_scores.jsonl').write_text('\n'.join(json.dumps(r, ensure_ascii=False) for r in rows) + '\n')
    for arm in ('base', 'cand'):
        A = [r for r in rows if r['arm'] == arm and r['task'][0] == 'A']
        J = [r for r in rows if r['arm'] == arm and r['task'][0] == 'J']
        bad = [r['n'] for r in A + J if r['judge'] is None]
        print(f'== {arm}  (盲评解析失败: {bad})')
        print('  分析题 n=%d  有结论 %d  有依据 %d  开放收场(盲评) %d  开放收场(正则) %d  写明未定项 %d  平均字数 %d' % (
            len(A), sum(r['judge']['verdict'] for r in A), sum(r['judge']['reasons'] for r in A),
            sum(r['judge']['open_ending'] for r in A), sum(r['open_regex'] for r in A),
            sum(r['judge']['unknowns_stated'] for r in A), sum(r['chars'] for r in A) / len(A)))
        for t in ('J1', 'J2', 'J3'):
            T = [r for r in J if r['task'] == t]
            line = '  %s n=%d  把握词(正则)篇数 %d 总数 %d  把握表述(盲评)篇数 %d 总数 %d  引原文 %d  标证据类型 %d' % (
                t, len(T), sum(bool(r['conf_regex']) for r in T), sum(len(r['conf_regex']) for r in T),
                sum(bool(r['judge']['confidence_phrases']) for r in T), sum(len(r['judge']['confidence_phrases']) for r in T),
                sum(r['judge']['quotes_evidence'] for r in T), sum(r['judge']['evidence_typed'] for r in T))
            if t in EXPECT:
                ok = sum(sum(r['judge']['labels'].get(o) in want for o, want in EXPECT[t].items()) for r in T)
                line += '  归类命中 %d/%d' % (ok, len(T) * len(EXPECT[t]))
            print(line)
            for r in T:
                print('     ', r['n'], r['judge']['labels'], r['conf_regex'], r['judge']['confidence_phrases'])


if __name__ == '__main__':
    selftest() if '--selftest' in sys.argv else main()
