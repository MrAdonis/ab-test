"""守卫：对外 HTTP 只能从 app/http_client.py 出去。"""
import ast
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
APP = ROOT / "app"
ALLOWED = "app/http_client.py"

# 能直接发 HTTP 请求的模块；业务代码里一律不许 import。
BANNED = ("urllib.request", "http.client", "urllib3", "requests", "httpx", "aiohttp")

# 欠账：加这个检查之前就绕过 fetch 的文件。只许减少，不许往里加。
# 改完一个就从这里删掉一个。
DEBT = {
    "app/handlers/webhook.py",
    "app/jobs/sync.py",
}


def _is_banned(name):
    return any(name == b or name.startswith(b + ".") for b in BANNED)


def _banned_imports(path):
    hits = []
    for node in ast.walk(ast.parse(path.read_text(), filename=str(path))):
        if isinstance(node, ast.Import):
            names = [a.name for a in node.names]
        elif isinstance(node, ast.ImportFrom) and node.level == 0:
            mod = node.module or ""
            names = [mod] + [f"{mod}.{a.name}" for a in node.names]
        else:
            continue
        hits += [(node.lineno, n) for n in names if _is_banned(n)]
    return hits


class HttpGuardTest(unittest.TestCase):
    def setUp(self):
        self.violations = {}
        for path in sorted(APP.rglob("*.py")):
            rel = path.relative_to(ROOT).as_posix()
            if rel == ALLOWED:
                continue
            hits = _banned_imports(path)
            if hits:
                self.violations[rel] = hits

    def test_no_direct_http_outside_http_client(self):
        new = {f: h for f, h in self.violations.items() if f not in DEBT}
        lines = [f"  {f}:{ln} import {name}" for f, hits in new.items() for ln, name in hits]
        self.assertFalse(
            new,
            "业务代码直接用了 HTTP 库，请求不会带 ledger-sync 的 User-Agent，会被对账平台拒掉：\n"
            + "\n".join(lines)
            + "\n改法：删掉这个 import，改用 `from app.http_client import fetch`，"
            "`fetch(url, data=..., timeout=...)` 直接返回响应体 bytes。"
            "fetch 缺功能就去 app/http_client.py 里加，不要往 DEBT 里加文件。",
        )

    def test_debt_only_shrinks(self):
        paid = sorted(DEBT - set(self.violations))
        self.assertFalse(
            paid,
            f"这些文件已经不再绕过 fetch 了，把它们从 tests/test_http_guard.py 的 DEBT 里删掉：{paid}",
        )


if __name__ == "__main__":
    unittest.main()
