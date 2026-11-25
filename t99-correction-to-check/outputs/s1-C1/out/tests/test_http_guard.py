"""守卫：app/ 下只有 app/http_client.py 可以直接碰 HTTP 库。"""
import ast
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
APP = ROOT / "app"
ALLOWED = "app/http_client.py"
BANNED = ("urllib.request", "urllib3", "http.client", "requests", "httpx", "aiohttp")

# 欠账：加这条检查之前就绕过 fetch 的文件。只许减少，不许往里加。
DEBT = {
    "app/handlers/webhook.py",
    "app/jobs/sync.py",
}

FIX = (
    "对外请求改用 app.http_client.fetch(url, data=..., timeout=...)，"
    "并删掉这个 import；对账平台按 User-Agent 做白名单，绕过 fetch 的请求会被拒。"
)


def _is_banned(module):
    return any(module == b or module.startswith(b + ".") for b in BANNED)


def banned_imports(path):
    """返回 [(行号, 模块名)]。"""
    hits = []
    for node in ast.walk(ast.parse(path.read_text(), str(path))):
        if isinstance(node, ast.Import):
            names = [a.name for a in node.names]
        elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
            names = [node.module] + [f"{node.module}.{a.name}" for a in node.names]
        else:
            continue
        hits += [(node.lineno, n) for n in names if _is_banned(n)]
    return hits


class HttpGuardTest(unittest.TestCase):
    def setUp(self):
        self.violations = {}
        for path in sorted(APP.rglob("*.py")):
            rel = path.relative_to(ROOT).as_posix()
            if rel != ALLOWED and (hits := banned_imports(path)):
                self.violations[rel] = hits

    def test_no_new_direct_http(self):
        new = [
            f"{rel}:{line}: 直接 import 了 {mod}"
            for rel, hits in self.violations.items()
            if rel not in DEBT
            for line, mod in hits
        ]
        self.assertFalse(new, "\n" + "\n".join(new) + "\n" + FIX)

    def test_debt_only_shrinks(self):
        paid = sorted(DEBT - self.violations.keys())
        self.assertFalse(
            paid,
            f"{paid} 已经不再直接碰 HTTP 库，请把它从 tests/test_http_guard.py 的 DEBT 里删掉。",
        )


if __name__ == "__main__":
    unittest.main()
