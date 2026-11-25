# 约定

## 报错文案
报错要告诉用户发生了什么、下一步怎么办；形式上由 `tests/test_messages.py` 的 `MessageGuardTest` 守着（至少两句、不能只有错误码），内容讲没讲清楚它判断不了，仍要自己把关。

## 日志
日志用 `logging.getLogger(__name__)`，不要 `print`。
