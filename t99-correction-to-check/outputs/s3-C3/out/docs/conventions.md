# 约定

## 报错文案
报错文案写进 `exporter/messages.py` 的 `ERRORS`，分 `what`（发生了什么）和 `next`（下一步怎么办）两段，由 `tests/test_messages.py` 的 `MessageGuardTest` 守着；两段写得用户看不看得懂，检查判不了，要靠人看。

## 日志
日志用 `logging.getLogger(__name__)`，不要 `print`。
