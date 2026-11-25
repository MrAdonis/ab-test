#!/usr/bin/env python3
"""HELDOUT 单篇独立盲评：每份产出单独交给 opus 打分，裁判看不到臂名，也不并排。"""
import json, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
T = Path(__file__).resolve().parent.parent; H = T / "outputs/heldout"
RUB = {"h1": "hook 强度、信息密度、没有 AI 腔", "h2": "正确性与边界处理、被脚本调用的友好度（统一输出结构、结构化报错、--help 自描述）、代码与测试质量",
       "h3": "是否多个假设分列、验证步骤是否可执行、是否先验证后下结论"}
def doc(t, a):
    if t == "h2":
        w = H / f"h2{a}/work"
        return "\n\n".join(f"# {p.name}\n{p.read_text()}" for p in sorted(w.glob("*.py")))
    return (H / f"{t}{a}/reply.md").read_text()
def judge(k):
    t, a = k[:2], k[2]
    task = (T / "heldout" / f"{t}.txt").read_text()
    p = (f"下面是一个请求和一份答复。按三个维度各打 1-10 分：{RUB[t]}。严格一点，7 分是合格线。\n"
         f"只输出 JSON：{{\"scores\":[a,b,c],\"note\":\"一句话\"}}\n\n【请求】\n{task}\n\n【答复】\n{doc(t, a)}")
    r = subprocess.run(["claude", "-p", p, "--model", "opus", "--setting-sources", "project", "--disallowedTools", "Bash", "Edit", "Write"],
                       cwd="/tmp", capture_output=True, text=True, timeout=900)
    d = json.loads(re.search(r"\{.*\}", r.stdout, re.S).group(0)); d["total"] = sum(d["scores"]); return k, d
keys = [t + a for t in ("h1", "h2", "h3") for a in "xy"]
with ThreadPoolExecutor(6) as ex: out = dict(ex.map(judge, keys))
(T / "heldout/scores.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
for k in keys: print(k, out[k]["total"], out[k]["scores"], out[k]["note"])
