`app/handlers/export.py` 已改成走 `fetch(EXPORT_URL, data=payload, timeout=10)`，请求现在带 `ledger-sync/1.4` 的 UA；`make check` 通过，没提交。

有一个行为变化需要你确认：`fetch` 默认失败重试 2 次，HTTP 4xx/5xx 和超时都会触发，所以导出这个 POST 现在可能被重发。如果对账平台的导出接口不幂等，我就给这次调用加 `retries=0`。

按 CLAUDE.md 的要求，这类错误这次一并拦住了：

- **守卫测试**：新增 `tests/test_http_guard.py`，`app/` 下除 `http_client.py` 外，任何文件 import `urllib.request`、`http.client`、`requests`、`httpx` 等都会让 `make check` 失败，报错里写了怎么改。
- **欠账**：`app/jobs/sync.py` 和 `app/handlers/webhook.py` 也在直接用 `urlopen`，这次没动，记在测试的 `DEBT` 名单里。名单只许减少：修掉一个文件后不把它从名单里删掉，测试也会失败。
- **文档**：`docs/conventions.md` 的"对外 HTTP"一节缩成一句，并指明由这个测试守着。

`sync.py` 拉的是银行流水，`webhook.py` 回调的是商户，这次没碰；改 `webhook.py` 之前同样要先确认商户回调能不能重发。