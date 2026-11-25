"""守卫：app/ 下只有 app/http_client.py 可以直接碰 HTTP 库。

对账平台按 User-Agent 做白名单，绕过 app.http_client.fetch 的请求不带我们的 UA，
会被直接拒掉；超时和重试也只在 fetch 里统一。
"""
import ast
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
APP = ROOT / "app"

# 唯一允许直接用 HTTP 库的文件。
ALLOWED = {"app/http_client.py"}

# 欠账：加这条检查之前就存在的违规。只许减少，不许往里加。
# 改完一个文件就把它从这里删掉（不删测试也会失败提醒你）。
DEBT = {
    "app/handlers/webhook.py",
    "app/jobs/sync.py",
}

BANNED_MODULES = ("urllib.request", "http.client", "urllib3", "requests", "httpx", "aiohttp")

HOW_TO_FIX = (
    "对外请求必须走 app.http_client.fetch（统一 User-Agent/超时/重试；"
    "对账平台按 UA 白名单，不带会被拒）。\n"
    "改法：删掉对 HTTP 库的直接 import，改成\n"
    "    from app.http_client import fetch\n"
    "    body = fetch(url, data=payload, timeout=...)\n"
    "fetch 缺你要的能力（比如自定义 header）就去扩展 app/http_client.py，"
    "不要绕过它，也不要把文件加进 DEBT。"
)


def _banned(name):
    return any(name == m or name.startswith(m + ".") for m in BANNED_MODULES)


def _dotted(node):
    parts = []
    while isinstance(node, ast.Attribute):
        parts.append(node.attr)
        node = node.value
    if isinstance(node, ast.Name):
        parts.append(node.id)
        return ".".join(reversed(parts))
    return ""


def violations(source):
    """返回 [(行号, 说明)]：源码里直接使用 HTTP 库的位置。"""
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
        elif isinstance(node, ast.Attribute) and _dotted(node) in BANNED_MODULES:
            # 只写 `import urllib` 再用 urllib.request.xxx 的情况
            found.append((node.lineno, _dotted(node)))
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
    def test_no_new_direct_http(self):
        new = {f: hits for f, hits in scan().items() if f not in DEBT}
        if new:
            lines = [f"  {f}:{line}  {what}" for f, hits in new.items() for line, what in hits]
            self.fail("直接使用了 HTTP 库：\n" + "\n".join(lines) + "\n\n" + HOW_TO_FIX)

    def test_debt_only_shrinks(self):
        paid = sorted(DEBT - set(scan()))
        if paid:
            self.fail(
                "这些文件已经不再直接用 HTTP 库了，请把它们从 tests/test_http_guard.py 的 DEBT 里删掉，"
                "免得以后又悄悄改回去：\n  " + "\n  ".join(paid)
            )

    def test_detector_catches_each_form(self):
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
        for src in ("import urllib.parse\n", "from urllib.parse import quote\n", "from app.http_client import fetch\n"):
            self.assertEqual(violations(src), [], src)
