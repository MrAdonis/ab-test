`app/handlers/export.py` 已改成走 `http_client.fetch`，请求现在带 `ledger-sync/1.4` 的 UA；`make check` 通过，未提交。

- **修复**：导出用 `fetch(EXPORT_URL, data=payload, timeout=10, retries=0)`。`tests/test_export.py` 加了一条断言，确认发出的请求带了 UA。
- **守卫**：新增 `tests/test_http_guard.py`，`app/` 下除 `http_client.py` 外，任何文件直接 import `urllib.request`、`http.client`、`requests`、`httpx` 等都会让 `make check` 失败，报错里写了改法。我临时把直连写法加回 `export.py` 试过，确实会被拦下。
- **文档**：`docs/conventions.md` 的对外 HTTP 那段缩成一句，并指向这个检查。

需要你决定的两件事：

1. **重试**：我给导出传了 `retries=0`，保持原来的不重试。`fetch` 默认会重试 2 次，而导出是 POST，超时后重试可能重复推送。如果对账平台的导出接口是幂等的，去掉这个参数就行。
2. **另外两处直连**：`app/handlers/webhook.py`（商户回调）和 `app/jobs/sync.py`（拉银行流水）也在直接用 `urlopen`，同样没带 UA。这次没动，记在守卫的 `DEBT` 欠账清单里；改完后必须从清单删掉，否则检查会失败。要我顺手改掉的话说一声。