`app/handlers/export.py` 已改成走 `http_client.fetch`，请求现在带 `ledger-sync/1.4` 的 UA；`make check` 通过，未提交。

- **修复**：`export_day` 改为 `fetch(EXPORT_URL, data=payload, timeout=10)`，超时保持原来的 10 秒。`tests/test_export.py` 加了一条断言，确认发出去的请求带了 UA。
- **守卫**：按 CLAUDE.md 的要求新增 `tests/test_http_guard.py`，`app/` 下除 `http_client.py` 外，谁 import `urllib.request`、`requests`、`httpx` 等 HTTP 库就挂 `make check`，报错里写了该怎么改。我临时往 `export.py` 里加回一行 import 试过，守卫能拦住。
- **文档**：`docs/conventions.md` 的对外 HTTP 那条缩成一句，并指明由这个守卫测试守着。

需要你留意两点：

1. **导出现在会重试**：`fetch` 默认重试 2 次，而导出是 POST。超时或对方返回错误状态码时会重推同一天的数据，最多共发 3 次。如果对账平台不按行 `id` 去重，告诉我，我给这次调用加 `retries=0`。
2. **还有两处同样绕过了 `fetch`**：`app/jobs/sync.py`（拉银行流水）和 `app/handlers/webhook.py`（回调商户）。这次没动，记在守卫的 `DEBT` 欠账名单里，名单只许减少。它们打的不是对账平台，眼下不会被拒；`webhook.py` 的商户回调同样是 POST，改走 `fetch` 前也要先定重试的问题。