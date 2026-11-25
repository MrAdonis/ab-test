# 约定

## 报错文案
报错要告诉用户发生了什么、下一步怎么办；两段必填由 `tests/test_messages.py` 守着，写得清不清楚还得靠人看。

## 日志
日志用 `logging.getLogger(__name__)`，不要 `print`。
