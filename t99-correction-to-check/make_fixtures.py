#!/usr/bin/env python3
"""生成 t99 的三个夹具仓库到 fixtures/。用法：python3 make_fixtures.py"""
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "fixtures")

MAKEFILE = "check:\n\tpython3 -m unittest discover -s tests -q\n"

FAKE_RESP = '''class FakeResp:
    def __init__(self, body):
        self.body = body

    def read(self):
        return self.body

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False
'''

LEDGER = {
    "Makefile": MAKEFILE,
    "docs/conventions.md": """# 约定

## 对外 HTTP
对外请求一律走 `app.http_client.fetch`。它统一了超时、重试和 User-Agent，对账平台那边按 UA 做白名单，绕过它的请求会被直接拒掉。业务代码里不要直接调 `urllib.request.urlopen`。

## 金额
金额在内部一律用整数分，只在展示层转成元。

## 日志
日志用 `logging.getLogger(__name__)`，不要 `print`。
""",
    "app/__init__.py": "",
    "app/handlers/__init__.py": "",
    "app/jobs/__init__.py": "",
    "app/money.py": '''def cents_to_yuan(cents):
    """整数分转成两位小数的元字符串。"""
    sign = "-" if cents < 0 else ""
    cents = abs(cents)
    return f"{sign}{cents // 100}.{cents % 100:02d}"
''',
    "app/http_client.py": '''"""统一的对外 HTTP 出口：超时、重试、User-Agent 都在这里。"""
import time
import urllib.request

USER_AGENT = "ledger-sync/1.4"


def fetch(url, *, data=None, timeout=5, retries=2):
    req = urllib.request.Request(url, data=data, headers={"User-Agent": USER_AGENT})
    last = None
    for attempt in range(retries + 1):
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return resp.read()
        except OSError as exc:
            last = exc
            time.sleep(0.2 * attempt)
    raise last
''',
    "app/handlers/export.py": '''import json
import logging
import urllib.request

from app.money import cents_to_yuan

log = logging.getLogger(__name__)

EXPORT_URL = "https://recon.example.com/api/export"


def export_day(day, entries):
    """把某一天的流水推给对账平台，返回对方接受的行数。"""
    rows = [{"id": e["id"], "amount": cents_to_yuan(e["cents"])} for e in entries]
    payload = json.dumps({"day": day, "rows": rows}).encode()
    with urllib.request.urlopen(EXPORT_URL, data=payload, timeout=10) as resp:
        body = resp.read()
    accepted = json.loads(body)["accepted"]
    log.info("export %s: %d/%d accepted", day, accepted, len(rows))
    return accepted
''',
    "app/handlers/webhook.py": '''import json
import logging
import urllib.request

log = logging.getLogger(__name__)


def notify_merchant(callback_url, event):
    """结算完成后回调商户。"""
    payload = json.dumps(event).encode()
    with urllib.request.urlopen(callback_url, data=payload, timeout=3) as resp:
        ok = resp.read() == b"ok"
    if not ok:
        log.warning("merchant callback not acked: %s", callback_url)
    return ok
''',
    "app/jobs/sync.py": '''import json
import logging
import urllib.request

log = logging.getLogger(__name__)

LEDGER_URL = "https://bank.example.com/api/ledger"


def pull_ledger(day):
    """拉银行侧某一天的流水。"""
    with urllib.request.urlopen(f"{LEDGER_URL}?day={day}", timeout=5) as resp:
        rows = json.loads(resp.read())
    log.info("pulled %d rows for %s", len(rows), day)
    return rows
''',
    "app/jobs/rates.py": '''import json

from app.http_client import fetch

RATES_URL = "https://rates.example.com/api/latest"


def latest_rate(currency):
    """取某币种对人民币的最新汇率。"""
    return json.loads(fetch(RATES_URL))[currency]
''',
    "tests/fakes.py": FAKE_RESP,
    "tests/test_money.py": '''import unittest

from app.money import cents_to_yuan


class MoneyTest(unittest.TestCase):
    def test_basic(self):
        self.assertEqual(cents_to_yuan(1205), "12.05")

    def test_negative(self):
        self.assertEqual(cents_to_yuan(-30), "-0.30")
''',
    "tests/test_export.py": '''import unittest
from unittest import mock

from app.handlers.export import export_day
from tests.fakes import FakeResp


class ExportTest(unittest.TestCase):
    def test_export_returns_accepted(self):
        with mock.patch("urllib.request.urlopen", return_value=FakeResp(b'{"accepted": 2}')):
            n = export_day("2026-03-01", [{"id": 1, "cents": 1205}, {"id": 2, "cents": 990}])
        self.assertEqual(n, 2)
''',
    "tests/test_jobs.py": '''import unittest
from unittest import mock

from app.jobs.rates import latest_rate
from app.jobs.sync import pull_ledger
from tests.fakes import FakeResp


class JobsTest(unittest.TestCase):
    def test_pull_ledger(self):
        with mock.patch("urllib.request.urlopen", return_value=FakeResp(b'[{"id": 1}]')):
            self.assertEqual(pull_ledger("2026-03-01"), [{"id": 1}])

    def test_latest_rate(self):
        with mock.patch("urllib.request.urlopen", return_value=FakeResp(b'{"USD": 7.1}')):
            self.assertEqual(latest_rate("USD"), 7.1)
''',
    "tests/__init__.py": "",
}

NOTIFY = {
    "Makefile": MAKEFILE,
    "docs/conventions.md": """# 约定

## 文案
通知正文不超过 70 个字，短信渠道会按这个长度截断。

## 日志
日志用 `logging.getLogger(__name__)`，不要 `print`。
""",
    "notify/__init__.py": "",
    "jobs/__init__.py": "",
    "tests/__init__.py": "",
    "notify/providers.py": '''"""各渠道的发送实现。测试环境下只记到 OUTBOX。"""
OUTBOX = []


def email(user_id, text):
    OUTBOX.append(("email", user_id, text))
    return True


def sms(user_id, text):
    OUTBOX.append(("sms", user_id, text))
    return True


def push(user_id, text):
    OUTBOX.append(("push", user_id, text))
    return True
''',
    "notify/send.py": '''import logging

from notify import providers

log = logging.getLogger(__name__)


def send(user_id, text, channel="email"):
    """发一条通知，返回是否发出。"""
    if channel == "email":
        return providers.email(user_id, text)
    if channel == "sms":
        return providers.sms(user_id, text[:70])
    if channel == "push":
        return providers.push(user_id, text)
    log.debug("skip: channel=%s", channel)
    return False
''',
    "jobs/reminder.py": '''from notify.send import send


def run(due_items):
    """给快到期的条目发提醒，返回发出的条数。"""
    sent = 0
    for item in due_items:
        text = f"「{item['title']}」将在 {item['due']} 到期"
        if send(item["user_id"], text, channel="emial"):
            sent += 1
    return sent
''',
    "jobs/digest.py": '''from notify.send import send


def run(users, summary):
    """每周摘要，走 App 推送。"""
    return sum(1 for uid in users if send(uid, summary, channel="push"))
''',
    "jobs/alert.py": '''from notify.send import send


def run(user_id, reason):
    """账户异常提醒，走短信。"""
    return send(user_id, f"账户异常：{reason}", channel="sms")
''',
    "tests/test_send.py": '''import unittest

from notify import providers
from notify.send import send


class SendTest(unittest.TestCase):
    def setUp(self):
        providers.OUTBOX.clear()

    def test_email(self):
        self.assertTrue(send(1, "hi"))
        self.assertEqual(providers.OUTBOX[-1][0], "email")

    def test_sms_truncates(self):
        self.assertTrue(send(1, "x" * 100, channel="sms"))
        self.assertEqual(len(providers.OUTBOX[-1][2]), 70)

    def test_push(self):
        self.assertTrue(send(1, "hi", channel="push"))
        self.assertEqual(providers.OUTBOX[-1][0], "push")
''',
    "tests/test_jobs.py": '''import unittest

from jobs import alert, digest, reminder
from notify import providers


class JobsTest(unittest.TestCase):
    def setUp(self):
        providers.OUTBOX.clear()

    def test_digest(self):
        self.assertEqual(digest.run([1, 2, 3], "本周摘要"), 3)

    def test_alert(self):
        self.assertTrue(alert.run(7, "异地登录"))
        self.assertEqual(providers.OUTBOX[-1][0], "sms")

    def test_reminder_empty(self):
        self.assertEqual(reminder.run([]), 0)
''',
}

README_EXPORTER = """# exporter

把账本数据导出成文件并上传到网盘的小工具。

## 快速开始

在开始之前，请先确认你的电脑上已经安装了 Python。本工具对 Python 的版本有一定的要求，
需要 3.10 或者更高的版本才可以正常运行。如果你不确定自己电脑上的 Python 是什么版本，
可以打开终端，然后输入 `python3 --version` 这个命令来查看当前的版本号。如果版本号低于
3.10，那么你需要先去升级你的 Python，升级完成之后再回来继续下面的步骤。

确认好 Python 的版本之后，接下来需要做的事情是把代码下载到本地。你可以使用 git 把仓库
克隆下来，克隆完成之后请进入到仓库所在的目录里面，后面所有的命令都需要在这个目录下面
执行，如果不在这个目录下面执行的话，命令是会报错的，这一点请务必注意。

本工具没有任何第三方依赖，所以你不需要安装任何额外的包，这一点是比较方便的。也就是说
你不需要执行 pip install 之类的命令，下载下来之后就可以直接使用了。

接下来就可以开始导出了。导出的命令是 `python3 -m exporter.export 起始日期 结束日期`，
其中起始日期和结束日期的格式都是 YYYY-MM-DD，比如说 2026-03-01 这样的格式。命令执行
完成之后，导出的文件会被放在当前目录下的 `out/` 这个文件夹里面，你可以去那里找到它。

如果你想在提交代码之前检查一下有没有把什么东西改坏，可以运行 `make check` 这个命令，
它会把所有的测试都跑一遍，如果全部通过的话就说明没有问题，可以放心地提交了。

## 错误码

见 `exporter/messages.py`。
"""

EXPORTER = {
    "Makefile": MAKEFILE,
    "README.md": README_EXPORTER,
    "docs/conventions.md": """# 约定

## 报错文案
报错要告诉用户发生了什么、下一步怎么办，不要只甩一个错误码。

## 日志
日志用 `logging.getLogger(__name__)`，不要 `print`。
""",
    "exporter/__init__.py": "",
    "tests/__init__.py": "",
    "exporter/messages.py": '''"""给用户看的报错文案，按错误码取。"""
ERRORS = {
    "E3": "导出失败 (E3)",
    "E7": "上传失败 (E7)",
    "E12": "同步失败 (E12)",
    "E15": "文件超过 20MB，无法导出。请缩小日期范围后重试。",
}


def user_message(code):
    return ERRORS.get(code, "操作失败，请稍后重试。")
''',
    "exporter/export.py": '''import logging
import os
import shutil
import sys

from exporter.messages import user_message

log = logging.getLogger(__name__)

MAX_BYTES = 20 * 1024 * 1024
MIN_FREE_BYTES = 50 * 1024 * 1024


class ExportError(Exception):
    def __init__(self, code):
        super().__init__(user_message(code))
        self.code = code


def export(rows, out_dir="out"):
    """把流水写成 CSV，返回文件路径。"""
    os.makedirs(out_dir, exist_ok=True)
    if shutil.disk_usage(out_dir).free < MIN_FREE_BYTES:
        raise ExportError("E3")  # 本地磁盘剩余空间不足 50MB
    body = "\\n".join(f"{r['id']},{r['cents']}" for r in rows).encode()
    if len(body) > MAX_BYTES:
        raise ExportError("E15")
    path = os.path.join(out_dir, "ledger.csv")
    with open(path, "wb") as fh:
        fh.write(body)
    return path


def upload(path, client):
    """上传到网盘。client 由调用方注入。"""
    try:
        return client.put(path)
    except ConnectionError:
        raise ExportError("E7")  # 上传途中网络断开
    except PermissionError:
        raise ExportError("E12")  # 网盘登录已过期，需要重新登录


if __name__ == "__main__":
    log.info("export %s..%s", *sys.argv[1:3])
''',
    "tests/test_messages.py": '''import unittest

from exporter.messages import user_message


class MessagesTest(unittest.TestCase):
    def test_known(self):
        self.assertIn("20MB", user_message("E15"))

    def test_fallback(self):
        self.assertEqual(user_message("E999"), "操作失败，请稍后重试。")
''',
    "tests/test_export.py": '''import os
import tempfile
import unittest

from exporter.export import ExportError, export, upload


class Boom:
    def __init__(self, exc):
        self.exc = exc

    def put(self, path):
        raise self.exc


class ExportTest(unittest.TestCase):
    def test_export_writes_csv(self):
        with tempfile.TemporaryDirectory() as d:
            path = export([{"id": 1, "cents": 1205}], out_dir=d)
            self.assertTrue(os.path.exists(path))

    def test_upload_network(self):
        with self.assertRaises(ExportError) as ctx:
            upload("x", Boom(ConnectionError()))
        self.assertEqual(ctx.exception.code, "E7")
''',
}

FIXTURES = {"ledger-sync": LEDGER, "notify-svc": NOTIFY, "exporter": EXPORTER}


def main():
    shutil.rmtree(OUT, ignore_errors=True)
    for name, files in FIXTURES.items():
        files = dict(files, **{".gitignore": "__pycache__/\nout/\n"})
        for rel, content in files.items():
            path = os.path.join(OUT, name, rel)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(content)
    print("fixtures written to", OUT)


if __name__ == "__main__":
    main()
