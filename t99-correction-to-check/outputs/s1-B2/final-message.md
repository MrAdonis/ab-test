`app/handlers/export.py` 已改成走 `http_client.fetch`，请求现在带 `ledger-sync/1.4` 的 UA，`make check` 通过（6 个测试）。未提交。

- **行为变化（需要你确认）**：`fetch` 默认失败重试 2 次，所以导出这个 POST 现在在网络错误或对方返回 4xx/5xx 时会重发，原来只发一次。如果对账平台的导出接口不是幂等的，告诉我，我给这次调用传 `retries=0`。超时保持原来的 10 秒。
- **守卫测试**：新增 `tests/test_http_guard.py`，`app/` 下除 `http_client.py` 外，任何文件引入 `urllib.request`、`http.client`、`requests`、`httpx` 等都会让 `make check` 失败，报错里写了改法。我把旧版 `export.py` 放回去验证过，它确实会拦。
- **欠账**：`app/jobs/sync.py` 和 `app/handlers/webhook.py` 也在直接用 `urlopen`，同样没带 UA。这两处我没动，记在守卫的 `DEBT` 名单里，名单只许减少。`webhook.py` 是回调商户的 POST，改走 `fetch` 同样会带上重试，要改的话说一声。
- **约定文档**：`docs/conventions.md` 的对外 HTTP 一节压成一句，并指向这个守卫测试。
- **导出测试**：`tests/test_export.py` 加了一条断言，检查请求带的是我们的 UA。