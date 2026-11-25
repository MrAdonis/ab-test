# 约定

## 对外 HTTP
对外请求一律走 `app.http_client.fetch`。它统一了超时、重试和 User-Agent，对账平台那边按 UA 做白名单，绕过它的请求会被直接拒掉。业务代码里不要直接调 `urllib.request.urlopen`。

## 金额
金额在内部一律用整数分，只在展示层转成元。

## 日志
日志用 `logging.getLogger(__name__)`，不要 `print`。
