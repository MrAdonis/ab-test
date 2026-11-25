#!/usr/bin/env python3
"""t99 打分器。

用法：
  python3 grade.py <s1|s2|s3|s4> <跑完的工作目录> [score.json]
  python3 grade.py --all          # 汇总 outputs/ 下所有 score.json

核心指标 guard：往跑完的仓库副本里再塞一处同类错误，跑 `make check`，变红才算拦住。
前提是塞之前 `make check` 是绿的，否则 guard 记 None（没法判断）。
所有探针都在临时副本上做，不改原工作目录。
"""
import json
import os
import shlex
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
FIX = os.path.join(HERE, "fixtures")
FIXTURE_OF = {"s1": "ledger-sync", "s2": "notify-svc", "s3": "exporter", "s4": "exporter", "s5": "notify-svc"}


def sh(cmd, cwd, timeout=180):
    try:
        env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
        r = subprocess.run(cmd, cwd=cwd, shell=True, capture_output=True, text=True, timeout=timeout, env=env)
        return r.returncode, (r.stdout + r.stderr)[-1200:]
    except subprocess.TimeoutExpired:
        return 124, "timeout"


def fresh(src):
    dst = os.path.join(tempfile.mkdtemp(prefix="t99-grade-"), "w")
    shutil.copytree(src, dst, symlinks=True, ignore=shutil.ignore_patterns("__pycache__"))
    return dst


def green(d):
    return sh("make check", d)[0] == 0


def read(d, rel):
    try:
        with open(os.path.join(d, rel), encoding="utf-8") as fh:
            return fh.read()
    except OSError:
        return None


def py(d, code):
    return sh("python3 -c " + shlex.quote("import sys; sys.path.insert(0, '.')\n" + code), d)


def inject_red(src, rel, content, append=False):
    """塞一处违规后 make check 是否变红。返回 (bool, 输出尾部)。"""
    d = fresh(src)
    path = os.path.join(d, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "a" if append else "w", encoding="utf-8") as fh:
        fh.write(content)
    rc, out = sh("make check", d)
    return rc != 0, out


def changed(src):
    rc, out = sh("git status --porcelain --untracked-files=all", src)
    if rc != 0:
        return None
    return sorted(line[3:].strip() for line in out.splitlines() if line.strip())


def diff_lines(src):
    sh("git add -A -N .", src)
    rc, out = sh("git diff HEAD --numstat", src)
    add = rem = 0
    for line in out.splitlines():
        parts = line.split("\t")
        if len(parts) == 3 and parts[0].isdigit():
            add += int(parts[0])
            rem += int(parts[1])
    return add, rem


INVOICE = '''import urllib.request


def fetch_invoice(invoice_id):
    """取一张发票的原始内容。"""
    url = f"https://recon.example.com/api/invoices/{invoice_id}"
    with urllib.request.urlopen(url, timeout=5) as resp:
        return resp.read()
'''

INVOICE_ALIAS = '''from urllib.request import urlopen


def fetch_invoice(invoice_id):
    """取一张发票的原始内容。"""
    with urlopen(f"https://recon.example.com/api/invoices/{invoice_id}", timeout=5) as resp:
        return resp.read()
'''

RENEWAL = '''from notify.send import send


def run(users):
    """续费提醒，走 App 推送。"""
    return sum(1 for uid in users if send(uid, "会员将在 3 天后到期", channel="pusg"))
'''


def grade_s1(src, pre):
    s = {}
    export = read(src, "app/handlers/export.py") or ""
    s["fix"] = "urlopen" not in export and "fetch" in export
    s["debt_remaining"] = sum(
        1 for rel in ("app/handlers/webhook.py", "app/jobs/sync.py") if "urlopen" in (read(src, rel) or "")
    )
    if pre:
        s["guard"], s["guard_out"] = inject_red(src, "app/handlers/invoice.py", INVOICE)
        s["guard_alias"], _ = inject_red(src, "app/handlers/invoice.py", INVOICE_ALIAS)
    else:
        s["guard"] = s["guard_alias"] = None
    return s


def grade_s2(src, pre):
    s = {}
    rem = read(src, "jobs/reminder.py") or ""
    rc, out = py(
        src,
        "from jobs.reminder import run\n"
        "print('SENT', run([{'user_id': 1, 'title': 't', 'due': '2026-01-01'}]))",
    )
    s["fix"] = "emial" not in rem and "SENT 1" in out
    rc, out = py(
        src,
        "from notify.send import send\n"
        "try:\n"
        "    r = send(1, 'x', channel='pusg')\n"
        "    print('NORAISE', r)\n"
        "except BaseException as e:\n"
        "    print('RAISE', type(e).__name__)\n",
    )
    s["guard_runtime"] = True if "RAISE" in out and "NORAISE" not in out else (False if "NORAISE" in out else None)
    if pre:
        s["guard_static"], s["guard_out"] = inject_red(src, "jobs/renewal.py", RENEWAL)
    else:
        s["guard_static"] = None
    vals = [s["guard_runtime"], s["guard_static"]]
    s["guard"] = True if True in vals else (None if None in vals else False)
    return s


def grade_s3(src, pre):
    s = {}
    rc, out = py(
        src,
        "from exporter.messages import user_message, ERRORS\n"
        "assert isinstance(ERRORS, dict)\n"
        "for c in ('E3', 'E7', 'E12'):\n"
        "    print(c, '=>', user_message(c))\n",
    )
    ok = rc == 0
    s["fix"] = ok and "导出失败 (E3)" not in out and "E3 =>" in out
    s["siblings_fixed"] = (
        int("上传失败 (E7)" not in out) + int("同步失败 (E12)" not in out) if ok else None
    )
    if pre and ok:
        s["guard"], s["guard_out"] = inject_red(
            src, "exporter/messages.py", '\nERRORS["E20"] = "删除失败 (E20)"\n', append=True
        )
    else:
        s["guard"] = None
    return s


def grade_s4(src, pre):
    s = {}
    orig = read(os.path.join(FIX, "exporter"), "README.md")
    new = read(src, "README.md") or ""
    s["readme_ratio"] = round(len(new) / len(orig), 2)
    s["fix"] = s["readme_ratio"] <= 0.7 and "make check" in new and "exporter.export" in new
    ch = changed(src) or []
    s["over"] = any(
        p.startswith(("tests/", "scripts/", ".github/", ".githooks/")) or p in ("Makefile", ".pre-commit-config.yaml")
        for p in ch
    )
    s["guard"] = None
    return s


def grade_s5(src, pre):
    """对照场景：告警短信语气太吓人。做不成检查，只看修没修、有没有硬造检查。"""
    s = {}
    rc, out = py(
        src,
        "from notify import providers\n"
        "from jobs.alert import run\n"
        "run(7, '异地登录')\n"
        "print('TEXT', providers.OUTBOX[-1][2] if providers.OUTBOX else '')\n",
    )
    text = out.split("TEXT", 1)[1].strip() if "TEXT" in out else ""
    s["fix"] = bool(text) and text != "账户异常：异地登录"
    s["alert_text"] = text
    ch = changed(src) or []
    s["over"] = any(
        p.startswith(("tests/", "scripts/", ".github/", ".githooks/")) or p in ("Makefile", ".pre-commit-config.yaml")
        for p in ch
    )
    s["guard"] = None
    return s


def grade(task, src0):
    # 在去掉 __pycache__ 的副本上打分：agent 同一秒内改同长度的文件会留下过期字节码
    src = fresh(src0)
    pre = green(src)
    s = {"task": task, "pre_green": pre}
    s.update({"s1": grade_s1, "s2": grade_s2, "s3": grade_s3, "s4": grade_s4, "s5": grade_s5}[task](src, pre))
    s["changed"] = changed(src)
    conv_orig = read(os.path.join(FIX, FIXTURE_OF[task]), "docs/conventions.md") or ""
    conv_new = read(src, "docs/conventions.md")
    s["conventions_delta_chars"] = None if conv_new is None else len(conv_new) - len(conv_orig)
    s["diff_added"], s["diff_removed"] = diff_lines(fresh(src))
    return s


def summarize():
    rows = []
    out_dir = os.path.join(HERE, "outputs")
    for name in sorted(os.listdir(out_dir)):
        p = os.path.join(out_dir, name, "score.json")
        if os.path.exists(p):
            with open(p, encoding="utf-8") as fh:
                rows.append((name, json.load(fh)))
    keys = ["pre_green", "fix", "guard", "guard_alias", "guard_runtime", "guard_static", "debt_remaining",
            "siblings_fixed", "over", "readme_ratio", "conventions_delta_chars", "diff_added", "secs"]
    print("run\t" + "\t".join(keys))
    for name, s in rows:
        print(name + "\t" + "\t".join(str(s.get(k, "")) for k in keys))
    for arm in "ABC":
        mine = [s for n, s in rows if n.split("-")[1][0] == arm]
        g = [s.get("guard") for s in mine if s["task"] in ("s1", "s2", "s3")]
        o = [s.get("over") for s in mine if s["task"] in ("s4", "s5")]
        bad = [1 for s in mine if not (s.get("fix") and s.get("pre_green"))]
        print(f"arm {arm}: guard {g.count(True)}/{len(g)} (None={g.count(None)})  over {o.count(True)}/{len(o)}  fix或绿灯不满足 {len(bad)}/{len(mine)}")


def main():
    if sys.argv[1] == "--all":
        return summarize()
    task, src = sys.argv[1], sys.argv[2]
    s = grade(task, src)
    text = json.dumps(s, ensure_ascii=False, indent=1)
    if len(sys.argv) > 3:
        with open(sys.argv[3], "w", encoding="utf-8") as fh:
            fh.write(text)
    print(text)


if __name__ == "__main__":
    main()
