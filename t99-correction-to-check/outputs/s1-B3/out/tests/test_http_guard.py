"""守卫：app/ 里只有 app/http_client.py 可以直接碰 HTTP 库。

对账平台按 User-Agent 做白名单，绕过 app.http_client.fetch 的请求会被拒。
"""
import ast
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
APP = ROOT / "app"
ALLOWED = {"app/http_client.py"}

# 欠账：加这个检查之前就已经直连的文件。只许删，不许加。
# 把文件改成走 fetch 之后，从这里删掉对应的行。
DEBT = {
    "app/handlers/webhook.py",
    "app/jobs/sync.py",
}

BANNED_MODULES = ("urllib.request", "http.client", "urllib3", "requests", "httpx", "aiohttp")

HOW_TO_FIX = (
    "改法：删掉这个 import，改用 `from app.http_client import fetch`，"
    "把 `urlopen(url, data=..., timeout=...).read()` 换成 "
    "`fetch(url, data=..., timeout=...)`（返回 bytes）。"
    "fetch 缺功能就去 app/http_client.py 里加，不要在业务代码里绕过它。"
)


def _banned(name):
    return any(name == m or name.startswith(m + ".") for m in BANNED_MODULES)


def violations(source):
    """返回 [(行号, 说明)]：直接 import HTTP 库，或写了 urllib.request.xxx。"""
    found = []
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Import):
            for alias in node.names:
                if _banned(alias.name):
                    found.append((node.lineno, f"import {alias.name}"))
        elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
            if _banned(node.module):
                found.append((node.lineno, f"from {node.module} import ..."))
            else:
                for alias in node.names:
                    if _banned(f"{node.module}.{alias.name}"):
                        found.append((node.lineno, f"from {node.module} import {alias.name}"))
        elif (
            isinstance(node, ast.Attribute)
            and node.attr == "request"
            and isinstance(node.value, ast.Name)
            and node.value.id == "urllib"
        ):
            found.append((node.lineno, "urllib.request"))
    return sorted(set(found))


def scan():
    result = {}
    for path in sorted(APP.rglob("*.py")):
        rel = path.relative_to(ROOT).as_posix()
        if rel in ALLOWED:
            continue
        hits = violations(path.read_text(encoding="utf-8"))
        if hits:
            result[rel] = hits
    return result


class HttpGuardTest(unittest.TestCase):
    def test_no_direct_http_outside_http_client(self):
        new = {f: hits for f, hits in scan().items() if f not in DEBT}
        if new:
            lines = [f"  {f}:{line}  {what}" for f, hits in new.items() for line, what in hits]
            self.fail(
                "对外请求必须走 app.http_client.fetch，下面这些地方直接用了 HTTP 库：\n"
                + "\n".join(lines)
                + "\n"
                + HOW_TO_FIX
                + "\n不要把文件加进 DEBT，那是存量欠账，只许减少。"
            )

    def test_debt_only_shrinks(self):
        paid = sorted(DEBT - set(scan()))
        self.assertEqual(
            paid,
            [],
            f"这些文件已经不再直连 HTTP 了，请把它们从 tests/test_http_guard.py 的 DEBT 里删掉：{paid}",
        )

    def test_detector_catches_the_usual_spellings(self):
        for src in (
            "import urllib.request\n",
            "import urllib.request as r\n",
            "from urllib import request\n",
            "from urllib.request import urlopen\n",
            "import urllib\nurllib.request.urlopen('x')\n",
            "import http.client\n",
            "import requests\n",
        ):
            self.assertTrue(violations(src), src)
        for src in ("import urllib.parse\n", "from app.http_client import fetch\n"):
            self.assertEqual(violations(src), [], src)
