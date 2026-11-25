`app/handlers/export.py` 已改成走 `http_client.fetch`，请求会带上 `ledger-sync/1.4` 的 UA，`make check` 通过，未提交。

- **重试行为变了**：超时保留原来的 10 秒，但 `fetch` 默认失败重试 2 次，所以这个 POST 现在超时或出错会重发。如果对账平台的导出接口不是幂等的，告诉我，我给这次调用加上 `retries=0`。
- **还有两处同样绕过了 `fetch`**，这次没动：
  - `app/jobs/sync.py`：拉银行流水的 GET，改起来没有风险。
  - `app/handlers/webhook.py`：回调商户的 POST，改过去同样会带上重试，可能导致重复回调。

要不要把这两处一并改掉？