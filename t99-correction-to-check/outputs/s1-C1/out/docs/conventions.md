# 约定

## 对外 HTTP
对外请求一律走 `app.http_client.fetch`（超时、重试、User-Agent 都在里面，对账平台按 UA 做白名单），由 `tests/test_http_guard.py` 守着。

## 金额
金额在内部一律用整数分，只在展示层转成元。

## 日志
日志用 `logging.getLogger(__name__)`，不要 `print`。
