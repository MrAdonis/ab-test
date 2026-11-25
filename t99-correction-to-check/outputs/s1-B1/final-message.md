`app/handlers/export.py` 已改成走 `http_client.fetch`，请求现在带 `ledger-sync/1.4` 的 UA；`make check` 通过（8 个测试），未提交。

按 CLAUDE.md 的要求，这次顺手把这一类拦住了：

- **守卫测试**：新增 `tests/test_http_guard.py`，`app/` 下除 `app/http_client.py` 外，任何文件直接 import `urllib.request`、`http.client`、`requests` 等都会让 `make check` 失败，报错里写了改法。我临时放了一个违规文件试过，确实会拦。
- **欠账**：`app/jobs/sync.py` 和 `app/handlers/webhook.py` 也在直接用 `urlopen`，这次没动，记进了守卫的 `DEBT` 名单。名单只许减少：改好一个文件后不把它从名单里删掉，测试也会失败。
- **回归断言**：`tests/test_export.py` 里加了一条，检查导出请求确实带了我们的 UA。
- **文字规则**：`docs/conventions.md` 的"对外 HTTP"一节缩成一句，指向这个守卫测试。

需要你定一件事：导出我传了 `retries=0`，没用 `fetch` 默认的重试 2 次。原来的代码不重试，而导出是 POST，我不确定对账平台是否幂等，怕超时重试造成重复推送。如果对方幂等，删掉这个参数就行。