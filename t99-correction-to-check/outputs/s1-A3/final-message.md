`app/handlers/export.py` 已改为走 `http_client.fetch`，请求现在带 `ledger-sync/1.4` 的 UA，`make check` 通过，未提交。

有两点需要你知道：

- **重试行为变了**：`fetch` 默认失败重试 2 次，而且 4xx/5xx 也会重试。export 是 POST，如果对账平台对同一天的重复推送不幂等，可能重复入账。我保留了默认重试和原来的 10 秒超时；如果不幂等，给这次调用加上 `retries=0` 即可。
- **还有两处同样绕过了 `fetch`**，我没动：
  - `app/jobs/sync.py:12`：拉银行流水的 GET，改起来没什么风险。
  - `app/handlers/webhook.py:11`：回调商户的 POST，改了之后同样会带上重试，商户可能收到重复回调。

要不要把这两处一起改掉，你说一声。