`app/handlers/export.py` 已改成走 `http_client.fetch`，请求现在带 `ledger-sync/1.4` 的 UA。`make check` 通过，改动未提交。

有一处行为变了：`fetch` 默认失败重试 2 次，所以导出这个 POST 现在超时或被拒时会重发（超时仍是 10 秒）。如果对账平台的导出接口不幂等，可能重复入账，那就该在这里传 `retries=0`，你确认一下。

按 CLAUDE.md 的要求，这次顺手把这一类错误拦住了：

- **守卫测试**：新增 `tests/test_http_guard.py`，`app/` 下除 `http_client.py` 外，任何文件 import `urllib.request`、`http.client`、`requests`、`httpx` 等都会让 `make check` 失败，报错里写了怎么改。我临时往 `rates.py` 加了一行违规 import 试过，确实会拦。
- **欠账**：`app/jobs/sync.py` 和 `app/handlers/webhook.py` 也在直接用 `urlopen`，同样没带 UA。这两处我没动，记进了守卫的 `DEBT` 名单，名单只许减少。
- **UA 断言**：`tests/test_export.py` 加了一条，检查导出请求确实带了 UA。
- **文档**：`docs/conventions.md` 的对外 HTTP 那段缩成一句，并指向这个守卫测试。

两处欠账里，`sync.py` 拉的是银行侧流水，`webhook.py` 回调的是商户，不是对账平台，所以暂时不会因为 UA 被拒。要我一并改成走 `fetch` 的话说一声，改完从 `DEBT` 里删掉即可。