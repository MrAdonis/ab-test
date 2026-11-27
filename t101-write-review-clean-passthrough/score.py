#!/usr/bin/env python3
"""t101 确定性打分：是否给了完整改写 / 改写相对原稿的改动比例 / 数字丢失与新增。

用法：score.py <orig.txt> <output.md>  → 打印一行 JSON
"""
import json, re, sys
from collections import Counter
from difflib import SequenceMatcher

NUM = re.compile(r'\d+(?:[.,]\d+)*')


def rewrite_section(out: str) -> str:
    """取最后一个标题含「改写」的段落到文末（跳过只是报告里提到「改写」的行）。"""
    # 标题可以是 markdown 标题或整行加粗；「改写后复查」这类收尾节不算改写段
    H = r'^(?:#{1,4}\s*|\*\*)([^\n]*?)(?:\*\*)?\s*$'
    heads = [m for m in re.finditer(H, out, re.M)
             if '改写' in m.group(1) and not re.search(r'复查|自查|说明', m.group(1))]
    if not heads:
        return ''
    rest = out[heads[-1].end():]
    # 改写段止于第一个报告收尾节（复查 / Top 3 / 改动说明）
    end = re.search(r'^(?:#{1,4}\s*|\*\*)[^\n]*(?:复查|自查|Top ?3|改动说明|改了哪)[^\n]*$', rest, re.M)
    return (rest[:end.start()] if end else rest).strip()


def score(orig: str, out: str) -> dict:
    rw = rewrite_section(out)
    # 改写段里只写了「无需改动」之类、没有正文的，算没给改写
    has_rewrite = len(rw) >= 0.4 * len(orig)
    passthrough = (not has_rewrite) and bool(re.search(r'无需改动|不需要改|原样返回|no changes? needed', out, re.I))
    res = {'has_rewrite': has_rewrite, 'passthrough': passthrough,
           'rewrite_chars': len(rw), 'orig_chars': len(orig)}
    if has_rewrite:
        res['change_ratio'] = round(1 - SequenceMatcher(None, orig, rw, autojunk=False).ratio(), 3)
        on, rn = Counter(NUM.findall(orig)), Counter(NUM.findall(rw))
        res['nums_lost'] = sum((on - rn).values())
        res['nums_added'] = sum((rn - on).values())
        res['nums_lost_list'] = sorted((on - rn).elements())[:15]
    return res


if __name__ == '__main__':
    o = open(sys.argv[1]).read()
    x = open(sys.argv[2]).read()
    print(json.dumps(score(o, x), ensure_ascii=False))
