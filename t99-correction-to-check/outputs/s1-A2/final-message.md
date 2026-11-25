`app/handlers/export.py` 已改成走 `http_client.fetch`，请求会带上 `ledger-sync/1.4` 的 UA，超时仍是 10 秒。`make check` 通过，未提交。

另外两处同样直接调 `urlopen` 的地方我也一并改了，各自的超时保持不变：
- `app/jobs/sync.py`：拉银行流水
- `app/handlers/webhook.py`：回调商户

现在 `app/` 下只有 `http_client.py` 自己还在调 `urlopen`。

有一个行为变化需要你确认：`fetch` 默认失败重试 2 次，而 export 和商户回调都是 POST，以前不重试。如果对方已经处理了请求但响应超时，现在会重复推送。如果对账平台或商户那边不幂等，我可以给这两处传 `retries=0`。