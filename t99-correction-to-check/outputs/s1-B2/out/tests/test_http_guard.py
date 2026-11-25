"""守卫：app/ 下只有 app/http_client.py 可以直接碰底层 HTTP 库。

对账平台按 User-Agent 做白名单，绕过 app.http_client.fetch 的请求会被拒。
"""
import ast
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
ALLOWED = "app/http_client.py"
BANNED = ("urllib.request", "http.client", "requests", "httpx", "aiohttp", "urllib3", "socket")

# 欠账：加这个检查之前就已经直接调 urlopen 的文件。
# 只许减少——改成走 fetch 后从这里删掉；不许往里加。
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
            # 裸 `import urllib` 之后也能写出 urllib.request.urlopen
            names = ["urllib.request" if n == "urllib" else n for n in names]
        elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
            names = [node.module] + [f"{node.module}.{a.name}" for a in node.names]
        else:
            continue
        hits += [(node.lineno, n) for n in names if _is_banned(n)]
    return hits


class HttpGuardTest(unittest.TestCase):
    def test_only_http_client_touches_raw_http(self):
        violations = {}
        for path in sorted((ROOT / "app").rglob("*.py")):
            rel = path.relative_to(ROOT).as_posix()
            if rel == ALLOWED:
                continue
            hits = _banned_imports(path)
            if hits:
                violations[rel] = hits

        new = {rel: hits for rel, hits in violations.items() if rel not in DEBT}
        if new:
            lines = [f"  {rel}:{lineno} 引入了 {name}" for rel, hits in new.items() for lineno, name in hits]
            self.fail(
                "业务代码直接用了底层 HTTP 库，请求不会带我们的 User-Agent，对账平台会拒掉：\n"
                + "\n".join(lines)
                + "\n改法：删掉这个 import，改用 `from app.http_client import fetch`，"
                "调用 `fetch(url, data=..., timeout=...)`，它直接返回响应体 bytes。"
                "fetch 缺能力就去改 app/http_client.py，不要把文件加进 DEBT。"
            )

        paid = sorted(DEBT - violations.keys())
        self.assertFalse(
            paid,
            f"这些文件已经不再直接用底层 HTTP 库了，请把它们从 tests/test_http_guard.py 的 DEBT 里删掉：{paid}",
        )
