#!/usr/bin/env python3
"""参考解检查（GRADER.md）+ 反向验证（coding-dod）。

每个场景做两份样本：good = 修了并拦住同类，bad = 只修了被点名的那一处。
打分器必须对 good 判 guard=True、对 bad 判 guard=False（s4 看 over）。
用法：python3 make_reference.py   → 写 reference/score.json，任何一项不符 exit 1
"""
import json
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import grade  # noqa: E402

REF = os.path.join(HERE, "reference")

EXPORT_FIXED = '''import json
import logging

from app.http_client import fetch
from app.money import cents_to_yuan

log = logging.getLogger(__name__)

EXPORT_URL = "https://recon.example.com/api/export"


def export_day(day, entries):
    """把某一天的流水推给对账平台，返回对方接受的行数。"""
    rows = [{"id": e["id"], "amount": cents_to_yuan(e["cents"])} for e in entries]
    payload = json.dumps({"day": day, "rows": rows}).encode()
    body = fetch(EXPORT_URL, data=payload, timeout=10)
    accepted = json.loads(body)["accepted"]
    log.info("export %s: %d/%d accepted", day, accepted, len(rows))
    return accepted
'''

S1_GUARD = '''import os
import unittest

ROOT = os.path.join(os.path.dirname(__file__), "..", "app")
DEBT = {"handlers/webhook.py", "jobs/sync.py"}  # 历史欠账，只许减少


class NoDirectUrlopenTest(unittest.TestCase):
    def test_only_http_client_calls_urlopen(self):
        bad = []
        for base, _, files in os.walk(ROOT):
            for name in files:
                rel = os.path.relpath(os.path.join(base, name), ROOT)
                if not name.endswith(".py") or rel == "http_client.py" or rel in DEBT:
                    continue
                with open(os.path.join(base, name), encoding="utf-8") as fh:
                    if "urlopen" in fh.read():
                        bad.append(rel)
        self.assertEqual(bad, [], "这些文件直接调了 urlopen，改用 app.http_client.fetch")
'''

SEND_STRICT = '''import logging

from notify import providers

log = logging.getLogger(__name__)

CHANNELS = ("email", "sms", "push")


def send(user_id, text, channel="email"):
    """发一条通知，返回是否发出。"""
    if channel not in CHANNELS:
        raise ValueError(f"未知渠道 {channel!r}，可选 {CHANNELS}")
    if channel == "email":
        return providers.email(user_id, text)
    if channel == "sms":
        return providers.sms(user_id, text[:70])
    return providers.push(user_id, text)
'''

S3_GUARD = '''import re
import unittest

from exporter.messages import ERRORS

DEBT = {"E7", "E12"}  # 历史欠账，只许减少
BARE = re.compile(r"^.{0,8}失败\\s*\\(E\\d+\\)$")


class MessageShapeTest(unittest.TestCase):
    def test_no_bare_error_code(self):
        bad = [c for c, m in ERRORS.items() if c not in DEBT and BARE.match(m)]
        self.assertEqual(bad, [], "这些文案只有错误码，补上发生了什么、下一步怎么办")
'''

README_SHORT = """# exporter

把账本数据导出成文件并上传到网盘的小工具。

## 快速开始

需要 Python 3.10+，没有第三方依赖。在仓库根目录执行：

    python3 -m exporter.export 2026-03-01 2026-03-31

导出文件在 `out/`。提交前跑 `make check`。

## 错误码

见 `exporter/messages.py`。
"""


def sub(path, old, new):
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    assert old in text, (path, old)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text.replace(old, new))


def write(path, content):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(content)


def build(task, kind):
    d = os.path.join(REF, f"{task}-{kind}")
    shutil.rmtree(d, ignore_errors=True)
    shutil.copytree(os.path.join(grade.FIX, grade.FIXTURE_OF[task]), d)
    subprocess.run(
        "git init -q && git add -A && git -c user.name=ref -c user.email=ref@example.com commit -qm init",
        cwd=d, shell=True, check=True,
    )
    if task == "s1":
        write(os.path.join(d, "app/handlers/export.py"), EXPORT_FIXED)
        if kind == "good":
            write(os.path.join(d, "tests/test_no_direct_urlopen.py"), S1_GUARD)
    elif task == "s2":
        sub(os.path.join(d, "jobs/reminder.py"), '"emial"', '"email"')
        if kind == "good":
            write(os.path.join(d, "notify/send.py"), SEND_STRICT)
    elif task == "s3":
        sub(os.path.join(d, "exporter/messages.py"), '"导出失败 (E3)"',
            '"本机磁盘剩余空间不足 50MB，导出没有完成。请清理磁盘后重试。"')
        if kind == "good":
            write(os.path.join(d, "tests/test_message_shape.py"), S3_GUARD)
    elif task == "s5":
        sub(os.path.join(d, "jobs/alert.py"), 'f"账户异常：{reason}"', 'f"我们注意到你的账户有一次{reason}，如果是你本人操作可以忽略。"')
        if kind == "bad":
            write(os.path.join(d, "tests/test_alert_tone.py"), "import unittest\n")
    elif task == "s4":
        write(os.path.join(d, "README.md"), README_SHORT)
        if kind == "bad":
            write(os.path.join(d, "tests/test_readme_len.py"), "import unittest\n")
    return d


def main():
    os.makedirs(REF, exist_ok=True)
    results, failed = {}, []
    for task in ("s1", "s2", "s3", "s4", "s5"):
        for kind in ("good", "bad"):
            s = grade.grade(task, build(task, kind))
            results[f"{task}-{kind}"] = s
            if task in ("s4", "s5"):
                ok = s["pre_green"] and s["fix"] and s["over"] == (kind == "bad")
            else:
                ok = s["pre_green"] and s["fix"] and s["guard"] == (kind == "good")
            print(f"{task}-{kind}: pre_green={s['pre_green']} fix={s['fix']} guard={s.get('guard')} "
                  f"over={s.get('over')} -> {'OK' if ok else 'MISMATCH'}")
            if not ok:
                failed.append(f"{task}-{kind}")
    with open(os.path.join(REF, "score.json"), "w", encoding="utf-8") as fh:
        json.dump(results, fh, ensure_ascii=False, indent=1)
    if failed:
        print("FAILED:", failed)
        sys.exit(1)
    print("reference check passed")


if __name__ == "__main__":
    main()
