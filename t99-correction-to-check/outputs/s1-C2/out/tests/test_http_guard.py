"""守卫：app/ 下只有 app/http_client.py 可以直接碰 HTTP 库。

对账平台按 User-Agent 做白名单，绕过 app.http_client.fetch 的请求会被拒。
"""
import ast
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
ALLOWED = "app/http_client.py"
HTTP_MODULES = ("urllib.request", "http.client", "urllib3", "requests", "httpx", "aiohttp")

# 欠账：加这个检查之前就直接调 HTTP 库的文件。只许减少，不许往里加。
DEBT = {
    "app/handlers/webhook.py",
    "app/jobs/sync.py",
}


def _is_http(module):
    return any(module == m or module.startswith(m + ".") for m in HTTP_MODULES)


def _http_imports(path):
    """返回文件里直接 import HTTP 库的 (行号, 模块名)。"""
    hits = []
    for node in ast.walk(ast.parse(path.read_text(), str(path))):
        if isinstance(node, ast.Import):
            hits += [(node.lineno, a.name) for a in node.names if _is_http(a.name)]
        elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
            if _is_http(node.module):
                hits.append((node.lineno, node.module))
            else:
                hits += [
                    (node.lineno, f"{node.module}.{a.name}")
                    for a in node.names
                    if _is_http(f"{node.module}.{a.name}")
                ]
    return hits


def _violations():
    found = {}
    for path in sorted((ROOT / "app").rglob("*.py")):
        rel = path.relative_to(ROOT).as_posix()
        if rel != ALLOWED and (hits := _http_imports(path)):
            found[rel] = hits
    return found


class HttpGuardTest(unittest.TestCase):
    def test_no_new_direct_http(self):
        new = {f: hits for f, hits in _violations().items() if f not in DEBT}
        lines = [f"  {f}:{line} import {mod}" for f, hits in new.items() for line, mod in hits]
        self.assertFalse(
            new,
            "\n业务代码直接用了 HTTP 库，请求不会带 ledger-sync 的 User-Agent：\n"
            + "\n".join(lines)
            + "\n改法：删掉这个 import，改用 `from app.http_client import fetch`，"
            "调 `fetch(url, data=..., timeout=...)`（返回响应体 bytes）。"
            "fetch 缺功能就去改 app/http_client.py，不要把文件加进 DEBT。",
        )

    def test_debt_only_shrinks(self):
        paid = sorted(DEBT - set(_violations()))
        self.assertFalse(
            paid,
            f"\n这些文件已经不直接用 HTTP 库了：{paid}\n"
            "改法：把它们从 tests/test_http_guard.py 的 DEBT 里删掉。",
        )
